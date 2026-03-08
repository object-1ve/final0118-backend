from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import List
import logging
from app.models.schemas import (
    QualityRecordCreate,
    QualityRecordResponse,
    QualityRecordListResponse
)
from app.models.database_models import CustomerServiceQualityRecord, CallRecord
from app.core.database import get_db
from app.core.auth import get_current_user
from datetime import datetime, timedelta

# 定义+8小时的函数
def get_utc8_now():
    return datetime.utcnow() + timedelta(hours=8)

logger = logging.getLogger(__name__)

quality_router = APIRouter(prefix="/quality", tags=["quality"])


@quality_router.post("/create", response_model=QualityRecordResponse)
async def create_quality_record(
    record: QualityRecordCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        quality_record = CustomerServiceQualityRecord(
            audio_file_path=record.audio_file_path,
            dominant_emotion=record.dominant_emotion,
            final_score=record.final_score,
            score_level=record.score_level,
            base_score=record.base_score,
            adjustment_score=record.adjustment_score,
            prob_angry=record.prob_angry,
            prob_happy=record.prob_happy,
            prob_neutral=record.prob_neutral,
            prob_sad=record.prob_sad,
            prob_surprised=record.prob_surprised,
            impact_angry=record.impact_angry,
            impact_happy=record.impact_happy,
            impact_neutral=record.impact_neutral,
            impact_sad=record.impact_sad,
            impact_surprised=record.impact_surprised,
            dist_positive=record.dist_positive,
            dist_neutral=record.dist_neutral,
            dist_negative=record.dist_negative,
            created_at=get_utc8_now()
        )
        
        db.add(quality_record)
        db.commit()
        db.refresh(quality_record)
        
        return QualityRecordResponse(
            id=quality_record.id,
            audio_file_path=quality_record.audio_file_path,
            dominant_emotion=quality_record.dominant_emotion,
            final_score=float(quality_record.final_score),
            score_level=quality_record.score_level,
            base_score=float(quality_record.base_score) if quality_record.base_score else None,
            adjustment_score=float(quality_record.adjustment_score),
            prob_angry=float(quality_record.prob_angry) if quality_record.prob_angry else None,
            prob_happy=float(quality_record.prob_happy) if quality_record.prob_happy else None,
            prob_neutral=float(quality_record.prob_neutral) if quality_record.prob_neutral else None,
            prob_sad=float(quality_record.prob_sad) if quality_record.prob_sad else None,
            prob_surprised=float(quality_record.prob_surprised) if quality_record.prob_surprised else None,
            impact_angry=float(quality_record.impact_angry) if quality_record.impact_angry else None,
            impact_happy=float(quality_record.impact_happy) if quality_record.impact_happy else None,
            impact_neutral=float(quality_record.impact_neutral) if quality_record.impact_neutral else None,
            impact_sad=float(quality_record.impact_sad) if quality_record.impact_sad else None,
            impact_surprised=float(quality_record.impact_surprised) if quality_record.impact_surprised else None,
            dist_positive=float(quality_record.dist_positive) if quality_record.dist_positive else None,
            dist_neutral=float(quality_record.dist_neutral) if quality_record.dist_neutral else None,
            dist_negative=float(quality_record.dist_negative) if quality_record.dist_negative else None,
            created_at=quality_record.created_at
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建质检记录失败: {str(e)}"
        )


@quality_router.get("/{record_id}", response_model=QualityRecordResponse)
async def get_quality_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    quality_record = db.query(CustomerServiceQualityRecord).filter(CustomerServiceQualityRecord.id == record_id).first()
    if not quality_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="质检记录不存在"
        )
    
    return QualityRecordResponse(
        id=quality_record.id,
        audio_file_path=quality_record.audio_file_path,
        dominant_emotion=quality_record.dominant_emotion,
        final_score=float(quality_record.final_score),
        score_level=quality_record.score_level,
        base_score=float(quality_record.base_score) if quality_record.base_score else None,
        adjustment_score=float(quality_record.adjustment_score),
        prob_angry=float(quality_record.prob_angry) if quality_record.prob_angry else None,
        prob_happy=float(quality_record.prob_happy) if quality_record.prob_happy else None,
        prob_neutral=float(quality_record.prob_neutral) if quality_record.prob_neutral else None,
        prob_sad=float(quality_record.prob_sad) if quality_record.prob_sad else None,
        prob_surprised=float(quality_record.prob_surprised) if quality_record.prob_surprised else None,
        impact_angry=float(quality_record.impact_angry) if quality_record.impact_angry else None,
        impact_happy=float(quality_record.impact_happy) if quality_record.impact_happy else None,
        impact_neutral=float(quality_record.impact_neutral) if quality_record.impact_neutral else None,
        impact_sad=float(quality_record.impact_sad) if quality_record.impact_sad else None,
        impact_surprised=float(quality_record.impact_surprised) if quality_record.impact_surprised else None,
        dist_positive=float(quality_record.dist_positive) if quality_record.dist_positive else None,
        dist_neutral=float(quality_record.dist_neutral) if quality_record.dist_neutral else None,
        dist_negative=float(quality_record.dist_negative) if quality_record.dist_negative else None,
        created_at=quality_record.created_at
    )


@quality_router.get("/record/{call_record_id}", response_model=QualityRecordResponse)
async def get_quality_record_by_call_record_id(
    call_record_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    logger.info(f"查询质检记录，call_record_id: {call_record_id}")
    
    quality_record = db.query(CustomerServiceQualityRecord).filter(
        CustomerServiceQualityRecord.call_record_id == call_record_id
    ).first()
    
    if not quality_record:
        logger.warning(f"质检记录不存在，call_record_id: {call_record_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="质检记录不存在"
        )
    
    call_record = db.query(CallRecord).filter(CallRecord.record_id == call_record_id).first()
    
    logger.info(f"找到质检记录: {quality_record.id}")
    return QualityRecordResponse(
        id=quality_record.id,
        audio_file_title=call_record.audio_title if call_record else "",
        dominant_emotion=quality_record.dominant_emotion,
        final_score=float(quality_record.final_score),
        score_level=quality_record.score_level,
        base_score=float(quality_record.base_score) if quality_record.base_score else None,
        adjustment_score=float(quality_record.adjustment_score),
        prob_angry=float(quality_record.prob_angry) if quality_record.prob_angry else None,
        prob_happy=float(quality_record.prob_happy) if quality_record.prob_happy else None,
        prob_neutral=float(quality_record.prob_neutral) if quality_record.prob_neutral else None,
        prob_sad=float(quality_record.prob_sad) if quality_record.prob_sad else None,
        prob_surprised=float(quality_record.prob_surprised) if quality_record.prob_surprised else None,
        impact_angry=float(quality_record.impact_angry) if quality_record.impact_angry else None,
        impact_happy=float(quality_record.impact_happy) if quality_record.impact_happy else None,
        impact_neutral=float(quality_record.impact_neutral) if quality_record.impact_neutral else None,
        impact_sad=float(quality_record.impact_sad) if quality_record.impact_sad else None,
        impact_surprised=float(quality_record.impact_surprised) if quality_record.impact_surprised else None,
        dist_positive=float(quality_record.dist_positive) if quality_record.dist_positive else None,
        dist_neutral=float(quality_record.dist_neutral) if quality_record.dist_neutral else None,
        dist_negative=float(quality_record.dist_negative) if quality_record.dist_negative else None,
        created_at=quality_record.created_at
    )


@quality_router.get("/", response_model=QualityRecordListResponse)
async def list_quality_records(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    records = db.query(CustomerServiceQualityRecord).order_by(CustomerServiceQualityRecord.created_at.desc()).offset(skip).limit(limit).all()
    
    record_list = []
    for record in records:
        record_list.append(QualityRecordResponse(
            id=record.id,
            audio_file_path=record.audio_file_path,
            dominant_emotion=record.dominant_emotion,
            final_score=float(record.final_score),
            score_level=record.score_level,
            base_score=float(record.base_score) if record.base_score else None,
            adjustment_score=float(record.adjustment_score),
            prob_angry=float(record.prob_angry) if record.prob_angry else None,
            prob_happy=float(record.prob_happy) if record.prob_happy else None,
            prob_neutral=float(record.prob_neutral) if record.prob_neutral else None,
            prob_sad=float(record.prob_sad) if record.prob_sad else None,
            prob_surprised=float(record.prob_surprised) if record.prob_surprised else None,
            impact_angry=float(record.impact_angry) if record.impact_angry else None,
            impact_happy=float(record.impact_happy) if record.impact_happy else None,
            impact_neutral=float(record.impact_neutral) if record.impact_neutral else None,
            impact_sad=float(record.impact_sad) if record.impact_sad else None,
            impact_surprised=float(record.impact_surprised) if record.impact_surprised else None,
            dist_positive=float(record.dist_positive) if record.dist_positive else None,
            dist_neutral=float(record.dist_neutral) if record.dist_neutral else None,
            dist_negative=float(record.dist_negative) if record.dist_negative else None,
            created_at=record.created_at
        ))
    
    total = db.query(CustomerServiceQualityRecord).count()
    
    return QualityRecordListResponse(
        records=record_list,
        total=total
    )


@quality_router.get("/emotion/{emotion}", response_model=QualityRecordListResponse)
async def get_records_by_emotion(
    emotion: str,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    records = db.query(CustomerServiceQualityRecord).filter(
        CustomerServiceQualityRecord.dominant_emotion == emotion
    ).order_by(CustomerServiceQualityRecord.created_at.desc()).offset(skip).limit(limit).all()
    
    record_list = []
    for record in records:
        record_list.append(QualityRecordResponse(
            id=record.id,
            audio_file_path=record.audio_file_path,
            dominant_emotion=record.dominant_emotion,
            final_score=float(record.final_score),
            score_level=record.score_level,
            base_score=float(record.base_score) if record.base_score else None,
            adjustment_score=float(record.adjustment_score),
            prob_angry=float(record.prob_angry) if record.prob_angry else None,
            prob_happy=float(record.prob_happy) if record.prob_happy else None,
            prob_neutral=float(record.prob_neutral) if record.prob_neutral else None,
            prob_sad=float(record.prob_sad) if record.prob_sad else None,
            prob_surprised=float(record.prob_surprised) if record.prob_surprised else None,
            impact_angry=float(record.impact_angry) if record.impact_angry else None,
            impact_happy=float(record.impact_happy) if record.impact_happy else None,
            impact_neutral=float(record.impact_neutral) if record.impact_neutral else None,
            impact_sad=float(record.impact_sad) if record.impact_sad else None,
            impact_surprised=float(record.impact_surprised) if record.impact_surprised else None,
            dist_positive=float(record.dist_positive) if record.dist_positive else None,
            dist_neutral=float(record.dist_neutral) if record.dist_neutral else None,
            dist_negative=float(record.dist_negative) if record.dist_negative else None,
            created_at=record.created_at
        ))
    
    total = db.query(CustomerServiceQualityRecord).filter(
        CustomerServiceQualityRecord.dominant_emotion == emotion
    ).count()
    
    return QualityRecordListResponse(
        records=record_list,
        total=total
    )


@quality_router.delete("/{record_id}")
async def delete_quality_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    quality_record = db.query(CustomerServiceQualityRecord).filter(CustomerServiceQualityRecord.id == record_id).first()
    if not quality_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="质检记录不存在"
        )
    
    db.delete(quality_record)
    db.commit()
    
    return {"message": "质检记录删除成功"}
