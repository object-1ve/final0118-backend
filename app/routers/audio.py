from fastapi import APIRouter, HTTPException, UploadFile, File, Depends, status
from fastapi.responses import Response, FileResponse
from sqlalchemy.orm import Session
from typing import List
import librosa
import io
import uuid
import logging
from app.models.schemas import AudioUploadResponse, CallRecordResponse, CallRecordListResponse, UserAudioRecordResponse, UserAudioRecordListResponse, BatchAudioUploadResponse, AudioManagementRecordResponse, AudioManagementResponse, EmployeeAnalysisRequest, EmployeeAnalysisResponse, EmployeeAnalysisStats, EmployeeAnalysisRecord, EmployeeRankingRequest, EmployeeRankingResponse, EmployeeRankingItem
from app.models.database_models import CallRecord, User, CustomerServiceQualityRecord
from app.core.database import get_db
from app.core.auth import get_current_user, require_admin, require_admin_or_inspector
from app.core.config import settings
from app.services.audio_service import AudioService
from app.services.quality_scoring_service import quality_scoring_service
from datetime import datetime, timedelta
from pathlib import Path

logger = logging.getLogger(__name__)


def format_file_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.2f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.2f} MB"

audio_router = APIRouter(prefix="/audio", tags=["audio"])


@audio_router.post("/upload/{user_id}", response_model=AudioUploadResponse)
async def upload_audio(
    user_id: int,
    file: UploadFile = File(...),
    duration: int = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if not AudioService.validate_file_format(file.filename):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的音频格式，支持的格式: {', '.join(settings.ALLOWED_AUDIO_FORMATS)}"
        )
    
    file_content = await file.read()
    
    if not AudioService.validate_file_size(len(file_content)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"文件大小超过限制，最大允许 {settings.MAX_FILE_SIZE // (1024*1024)} MB"
        )
    
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    try:
        audio_file = io.BytesIO(file_content)
        y, sr = librosa.load(audio_file)
        
        if duration is None:
            duration = int(librosa.get_duration(y=y, sr=sr))
        
        record_id = str(uuid.uuid4())
        file_ext = Path(file.filename).suffix
        filename = f"{record_id}{file_ext}"
        file_path = AudioService.save_audio_file(file_content, filename)
        
        call_record = CallRecord(
            record_id=record_id,
            user_id=user_id,
            upload_time=datetime.utcnow() + timedelta(hours=8),
            duration=duration,
            audio=str(file_path),
            audio_title=file.filename,
            audio_size=format_file_size(len(file_content))
        )
        
        db.add(call_record)
        db.commit()
        db.refresh(call_record)
        
        try:
            score_result = quality_scoring_service.score_audio_file(str(file_path.absolute()))
            if score_result:
                quality_record = CustomerServiceQualityRecord(
                    call_record_id=record_id,
                    audio_file_path=str(file_path),
                    dominant_emotion=score_result['dominant_emotion'],
                    final_score=score_result['final_score'],
                    score_level=score_result['score_level'],
                    base_score=score_result['base_score'],
                    adjustment_score=score_result['adjustment_score'],
                    prob_angry=score_result['prob_angry'],
                    prob_happy=score_result['prob_happy'],
                    prob_neutral=score_result['prob_neutral'],
                    prob_sad=score_result['prob_sad'],
                    prob_surprised=score_result['prob_surprised'],
                    impact_angry=score_result['impact_angry'],
                    impact_happy=score_result['impact_happy'],
                    impact_neutral=score_result['impact_neutral'],
                    impact_sad=score_result['impact_sad'],
                    impact_surprised=score_result['impact_surprised'],
                    dist_positive=score_result['dist_positive'],
                    dist_neutral=score_result['dist_neutral'],
                    dist_negative=score_result['dist_negative'],
                    created_at=datetime.utcnow() + timedelta(hours=8)
                )
                db.add(quality_record)
                db.commit()
        except Exception as e:
            logger.error(f"质量评分失败，但不影响上传: {str(e)}")
        
        return AudioUploadResponse(
            record_id=call_record.record_id,
            user_id=call_record.user_id,
            upload_time=call_record.upload_time,
            duration=call_record.duration,
            audio=call_record.audio,
            audio_title=call_record.audio_title,
            audio_size=call_record.audio_size
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"文件上传失败: {str(e)}"
        )


@audio_router.post("/upload/batch/{user_id}", response_model=BatchAudioUploadResponse)
async def upload_audio_batch(
    user_id: int,
    files: List[UploadFile] = File(...),
    duration: int = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    results = []
    errors = []
    success_count = 0
    failed_count = 0
    
    for file in files:
        try:
            if not AudioService.validate_file_format(file.filename):
                errors.append(f"{file.filename}: 不支持的音频格式")
                failed_count += 1
                continue
            
            file_content = await file.read()
            
            if not AudioService.validate_file_size(len(file_content)):
                errors.append(f"{file.filename}: 文件大小超过限制")
                failed_count += 1
                continue
            
            audio_file = io.BytesIO(file_content)
            y, sr = librosa.load(audio_file)
            
            file_duration = duration
            if file_duration is None:
                file_duration = int(librosa.get_duration(y=y, sr=sr))
                if file_duration == 0:
                    file_duration = 28800
            
            record_id = str(uuid.uuid4())
            file_ext = Path(file.filename).suffix
            filename = f"{record_id}{file_ext}"
            file_path = AudioService.save_audio_file(file_content, filename)
            
            call_record = CallRecord(
                record_id=record_id,
                user_id=user_id,
                upload_time=datetime.utcnow() + timedelta(hours=8),
                duration=file_duration,
                audio=str(file_path),
                audio_title=file.filename,
                audio_size=format_file_size(len(file_content))
            )
            
            db.add(call_record)
            db.commit()
            db.refresh(call_record)
            
            try:
                score_result = quality_scoring_service.score_audio_file(str(file_path.absolute()))
                if score_result:
                    quality_record = CustomerServiceQualityRecord(
                        call_record_id=record_id,
                        audio_file_path=str(file_path),
                        dominant_emotion=score_result['dominant_emotion'],
                        final_score=score_result['final_score'],
                        score_level=score_result['score_level'],
                        base_score=score_result['base_score'],
                        adjustment_score=score_result['adjustment_score'],
                        prob_angry=score_result['prob_angry'],
                        prob_happy=score_result['prob_happy'],
                        prob_neutral=score_result['prob_neutral'],
                        prob_sad=score_result['prob_sad'],
                        prob_surprised=score_result['prob_surprised'],
                        impact_angry=score_result['impact_angry'],
                        impact_happy=score_result['impact_happy'],
                        impact_neutral=score_result['impact_neutral'],
                        impact_sad=score_result['impact_sad'],
                        impact_surprised=score_result['impact_surprised'],
                        dist_positive=score_result['dist_positive'],
                        dist_neutral=score_result['dist_neutral'],
                        dist_negative=score_result['dist_negative'],
                        created_at=datetime.utcnow() + timedelta(hours=8)
                    )
                    db.add(quality_record)
                    db.commit()
            except Exception as e:
                logger.error(f"质量评分失败，但不影响上传: {str(e)}")
            
            results.append(AudioUploadResponse(
                record_id=call_record.record_id,
                user_id=call_record.user_id,
                upload_time=call_record.upload_time,
                duration=call_record.duration,
                audio=call_record.audio,
                audio_title=call_record.audio_title,
                audio_size=call_record.audio_size
            ))
            success_count += 1
            
        except Exception as e:
            errors.append(f"{file.filename}: {str(e)}")
            failed_count += 1
    
    return BatchAudioUploadResponse(
        success_count=success_count,
        failed_count=failed_count,
        results=results,
        errors=errors
    )


@audio_router.get("/download/{record_id}")
async def download_audio(
    record_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    call_record = db.query(CallRecord).filter(CallRecord.record_id == record_id).first()
    if not call_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="通话记录不存在"
        )
    
    if not call_record.audio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="音频文件不存在"
        )
    
    from pathlib import Path
    file_path = Path(call_record.audio)
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="音频文件不存在于服务器"
        )
    
    audio_format = AudioService.get_audio_format(file_path.name)
    
    return FileResponse(
        path=str(file_path),
        media_type=f"audio/{audio_format}",
        filename=file_path.name
    )


@audio_router.get("/info/{record_id}", response_model=CallRecordResponse)
async def get_audio_info(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    call_record = db.query(CallRecord).filter(CallRecord.record_id == record_id).first()
    if not call_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="通话记录不存在"
        )
    
    return CallRecordResponse(
        record_id=call_record.record_id,
        user_id=call_record.user_id,
        upload_time=call_record.upload_time,
        duration=call_record.duration,
        audio=call_record.audio,
        audio_title=call_record.audio_title,
        audio_size=call_record.audio_size
    )


@audio_router.get("/user/{user_id}", response_model=UserAudioRecordListResponse)
async def get_user_audio_records(
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    records = db.query(CallRecord).filter(CallRecord.user_id == user_id).offset(skip).limit(limit).all()
    
    record_responses = []
    for record in records:
        quality_record = db.query(CustomerServiceQualityRecord).filter(
            CustomerServiceQualityRecord.call_record_id == record.record_id
        ).first()
        
        score_level = None
        if quality_record:
            score_level = quality_record.score_level
        
        record_responses.append(UserAudioRecordResponse(
            record_id=record.record_id,
            upload_time=record.upload_time,
            duration=record.duration,
            audio=record.audio,
            audio_title=record.audio_title,
            audio_size=record.audio_size,
            score_level=score_level
        ))
    
    total = db.query(CallRecord).filter(CallRecord.user_id == user_id).count()
    
    return UserAudioRecordListResponse(
        records=record_responses,
        total=total
    )


@audio_router.get("/", response_model=CallRecordListResponse)
async def list_audio_records(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    records = db.query(CallRecord).offset(skip).limit(limit).all()
    
    record_responses = []
    for record in records:
        record_responses.append(CallRecordResponse(
            record_id=record.record_id,
            user_id=record.user_id,
            upload_time=record.upload_time,
            duration=record.duration,
            audio=record.audio,
            audio_title=record.audio_title,
            audio_size=record.audio_size
        ))
    
    total = db.query(CallRecord).count()
    
    return CallRecordListResponse(
        records=record_responses,
        total=total
    )


@audio_router.get("/all", response_model=AudioManagementResponse)
async def list_all_audio_records(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin_or_inspector)
):
    records = db.query(CallRecord).order_by(CallRecord.upload_time.desc()).offset(skip).limit(limit).all()
    
    record_responses = []
    for record in records:
        quality_record = db.query(CustomerServiceQualityRecord).filter(
            CustomerServiceQualityRecord.call_record_id == record.record_id
        ).first()
        
        score_level = None
        if quality_record:
            score_level = quality_record.score_level
        
        record_responses.append(AudioManagementRecordResponse(
            record_id=record.record_id,
            user_id=record.user_id,
            upload_time=record.upload_time,
            duration=record.duration,
            audio=record.audio,
            audio_title=record.audio_title,
            audio_size=record.audio_size,
            score_level=score_level
        ))
    
    total = db.query(CallRecord).count()
    
    return AudioManagementResponse(
        records=record_responses,
        total=total
    )


@audio_router.delete("/{record_id}")
async def delete_audio(
    record_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    call_record = db.query(CallRecord).filter(CallRecord.record_id == record_id).first()
    if not call_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="通话记录不存在"
        )
    
    file_path = Path(call_record.audio)
    if file_path.exists():
        AudioService.delete_audio_file(file_path.name)
    
    db.delete(call_record)
    db.commit()
    
    return {"message": "音频文件删除成功"}


@audio_router.post("/employee/analysis", response_model=EmployeeAnalysisResponse)
async def analyze_employee_audio(
    request: EmployeeAnalysisRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin_or_inspector)
):
    user = db.query(User).filter(User.user_id == request.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    call_records = db.query(CallRecord).filter(
        CallRecord.user_id == request.user_id,
        CallRecord.upload_time >= request.start_date,
        CallRecord.upload_time <= request.end_date
    ).order_by(CallRecord.upload_time.desc()).all()
    
    if not call_records:
        return EmployeeAnalysisResponse(
            user_id=request.user_id,
            start_date=request.start_date,
            end_date=request.end_date,
            stats=EmployeeAnalysisStats(
                total_calls=0,
                avg_score=0.0,
                score_distribution={},
                emotion_distribution={},
                avg_emotion_distribution={}
            ),
            records=[]
        )
    
    records_with_quality = []
    for record in call_records:
        quality_record = db.query(CustomerServiceQualityRecord).filter(
            CustomerServiceQualityRecord.call_record_id == record.record_id
        ).first()
        
        if quality_record:
            records_with_quality.append({
                'record': record,
                'quality': quality_record
            })
    
    total_calls = len(records_with_quality)
    total_score = sum(float(q['quality'].final_score) for q in records_with_quality)
    avg_score = total_score / total_calls if total_calls > 0 else 0.0
    
    score_distribution = {'A': 0, 'B': 0, 'C': 0, 'D': 0, 'E': 0}
    for item in records_with_quality:
        level = item['quality'].score_level
        if level in score_distribution:
            score_distribution[level] += 1
    
    emotion_distribution = {'ANGRY': 0, 'HAPPY': 0, 'NEUTRAL': 0, 'SAD': 0, 'SURPRISED': 0}
    for item in records_with_quality:
        emotion = item['quality'].dominant_emotion
        if emotion in emotion_distribution:
            emotion_distribution[emotion] += 1
    
    avg_emotion_distribution = {
        'prob_angry': 0.0,
        'prob_happy': 0.0,
        'prob_neutral': 0.0,
        'prob_sad': 0.0,
        'prob_surprised': 0.0,
        'dist_positive': 0.0,
        'dist_neutral': 0.0,
        'dist_negative': 0.0
    }
    
    for item in records_with_quality:
        q = item['quality']
        if q.prob_angry is not None:
            avg_emotion_distribution['prob_angry'] += float(q.prob_angry)
        if q.prob_happy is not None:
            avg_emotion_distribution['prob_happy'] += float(q.prob_happy)
        if q.prob_neutral is not None:
            avg_emotion_distribution['prob_neutral'] += float(q.prob_neutral)
        if q.prob_sad is not None:
            avg_emotion_distribution['prob_sad'] += float(q.prob_sad)
        if q.prob_surprised is not None:
            avg_emotion_distribution['prob_surprised'] += float(q.prob_surprised)
        if q.dist_positive is not None:
            avg_emotion_distribution['dist_positive'] += float(q.dist_positive)
        if q.dist_neutral is not None:
            avg_emotion_distribution['dist_neutral'] += float(q.dist_neutral)
        if q.dist_negative is not None:
            avg_emotion_distribution['dist_negative'] += float(q.dist_negative)
    
    for key in avg_emotion_distribution:
        avg_emotion_distribution[key] = round(avg_emotion_distribution[key] / total_calls, 4) if total_calls > 0 else 0.0
    
    record_responses = []
    for item in records_with_quality:
        record = item['record']
        quality = item['quality']
        record_responses.append(EmployeeAnalysisRecord(
            record_id=record.record_id,
            upload_time=record.upload_time,
            duration=record.duration,
            audio_title=record.audio_title,
            dominant_emotion=quality.dominant_emotion,
            final_score=float(quality.final_score),
            score_level=quality.score_level,
            prob_angry=float(quality.prob_angry) if quality.prob_angry is not None else None,
            prob_happy=float(quality.prob_happy) if quality.prob_happy is not None else None,
            prob_neutral=float(quality.prob_neutral) if quality.prob_neutral is not None else None,
            prob_sad=float(quality.prob_sad) if quality.prob_sad is not None else None,
            prob_surprised=float(quality.prob_surprised) if quality.prob_surprised is not None else None,
            dist_positive=float(quality.dist_positive) if quality.dist_positive is not None else None,
            dist_neutral=float(quality.dist_neutral) if quality.dist_neutral is not None else None,
            dist_negative=float(quality.dist_negative) if quality.dist_negative is not None else None
        ))
    
    return EmployeeAnalysisResponse(
        user_id=request.user_id,
        start_date=request.start_date,
        end_date=request.end_date,
        stats=EmployeeAnalysisStats(
            total_calls=total_calls,
            avg_score=round(avg_score, 2),
            score_distribution=score_distribution,
            emotion_distribution=emotion_distribution,
            avg_emotion_distribution=avg_emotion_distribution
        ),
        records=record_responses
    )


@audio_router.post("/employee/ranking", response_model=EmployeeRankingResponse)
async def get_employee_ranking(
    request: EmployeeRankingRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin_or_inspector)
):
    from sqlalchemy import func
    
    users = db.query(User).all()
    user_rankings = []
    
    for user in users:
        call_records = db.query(CallRecord).filter(
            CallRecord.user_id == user.user_id,
            CallRecord.upload_time >= request.start_date,
            CallRecord.upload_time <= request.end_date
        ).all()
        
        if not call_records:
            continue
        
        records_with_quality = []
        for record in call_records:
            quality_record = db.query(CustomerServiceQualityRecord).filter(
                CustomerServiceQualityRecord.call_record_id == record.record_id
            ).first()
            
            if quality_record:
                records_with_quality.append({
                    'record': record,
                    'quality': quality_record
                })
        
        if not records_with_quality:
            continue
        
        scores = [float(item['quality'].final_score) for item in records_with_quality]
        total_calls = len(scores)
        
        if total_calls == 0:
            continue
        
        avg_score = sum(scores) / total_calls
        median_score = sorted(scores)[total_calls // 2]
        min_score = min(scores)
        max_score = max(scores)
        failed_count = sum(1 for s in scores if s < 50)
        pass_rate = (total_calls - failed_count) / total_calls * 100
        
        user_rankings.append({
            'user_id': user.user_id,
            'username': user.username,
            'total_calls': total_calls,
            'avg_score': avg_score,
            'median_score': median_score,
            'min_score': min_score,
            'max_score': max_score,
            'failed_count': failed_count,
            'pass_rate': pass_rate
        })
    
    user_rankings.sort(key=lambda x: x['avg_score'], reverse=True)
    
    ranking_items = []
    for i, ranking in enumerate(user_rankings, 1):
        ranking_items.append(EmployeeRankingItem(
            user_id=ranking['user_id'],
            username=ranking['username'],
            total_calls=ranking['total_calls'],
            avg_score=round(ranking['avg_score'], 2),
            median_score=round(ranking['median_score'], 2),
            min_score=round(ranking['min_score'], 2),
            max_score=round(ranking['max_score'], 2),
            failed_count=ranking['failed_count'],
            pass_rate=round(ranking['pass_rate'], 2),
            rank=i
        ))
    
    return EmployeeRankingResponse(
        start_date=request.start_date,
        end_date=request.end_date,
        total_employees=len(ranking_items),
        rankings=ranking_items
    )
