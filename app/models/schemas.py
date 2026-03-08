from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class Item(BaseModel):
    id: Optional[int] = None
    name: str
    description: Optional[str] = None
    price: float
    quantity: int = 1


class ItemCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    quantity: int = 1


class ItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    quantity: Optional[int] = None


class UserLogin(BaseModel):
    username: str
    password: str


class UserRegister(BaseModel):
    username: str
    password: str
    role: str = "agent"


class UserResponse(BaseModel):
    user_id: int
    username: str
    role: str
    last_login: Optional[datetime] = None
    created_at: datetime


class UserUpdate(BaseModel):
    username: Optional[str] = None
    password: Optional[str] = None
    old_password: Optional[str] = None
    role: Optional[str] = None


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse
    success: bool = True


class UserListResponse(BaseModel):
    users: List[UserResponse]
    total: int


class CallRecordCreate(BaseModel):
    user_id: int
    duration: Optional[int] = None


class CallRecordResponse(BaseModel):
    record_id: str
    user_id: int
    upload_time: datetime
    duration: Optional[int] = None
    audio: Optional[str] = None
    audio_title: Optional[str] = None
    audio_size: Optional[str] = None


class UserAudioRecordResponse(BaseModel):
    record_id: str
    upload_time: datetime
    duration: Optional[int] = None
    audio: Optional[str] = None
    audio_title: Optional[str] = None
    audio_size: Optional[str] = None
    score_level: Optional[str] = None


class AudioUploadResponse(BaseModel):
    record_id: str
    user_id: int
    upload_time: datetime
    duration: Optional[int] = None
    audio: str
    audio_title: str
    audio_size: str
    message: str = "音频文件上传成功"


class BatchAudioUploadResponse(BaseModel):
    success_count: int
    failed_count: int
    results: List[AudioUploadResponse]
    errors: List[str] = []


class AudioDownloadResponse(BaseModel):
    record_id: str
    audio: bytes
    filename: str


class AudioManagementRecordResponse(BaseModel):
    record_id: str
    user_id: int
    upload_time: datetime
    duration: Optional[int] = None
    audio: Optional[str] = None
    audio_title: Optional[str] = None
    audio_size: Optional[str] = None
    score_level: Optional[str] = None


class AudioManagementResponse(BaseModel):
    records: List[AudioManagementRecordResponse]
    total: int


class CallRecordListResponse(BaseModel):
    records: List[CallRecordResponse]
    total: int


class UserAudioRecordListResponse(BaseModel):
    records: List[UserAudioRecordResponse]
    total: int


class QualityRecordCreate(BaseModel):
    audio_file_path: str
    dominant_emotion: str
    final_score: float
    score_level: str
    base_score: Optional[float] = 60.00
    adjustment_score: float
    prob_angry: Optional[float] = None
    prob_happy: Optional[float] = None
    prob_neutral: Optional[float] = None
    prob_sad: Optional[float] = None
    prob_surprised: Optional[float] = None
    impact_angry: Optional[float] = 0.00
    impact_happy: Optional[float] = 0.00
    impact_neutral: Optional[float] = 0.00
    impact_sad: Optional[float] = 0.00
    impact_surprised: Optional[float] = 0.00
    dist_positive: Optional[float] = None
    dist_neutral: Optional[float] = None
    dist_negative: Optional[float] = None


class QualityRecordResponse(BaseModel):
    id: int
    audio_file_title: str
    dominant_emotion: str
    final_score: float
    score_level: str
    base_score: Optional[float]
    adjustment_score: float
    prob_angry: Optional[float]
    prob_happy: Optional[float]
    prob_neutral: Optional[float]
    prob_sad: Optional[float]
    prob_surprised: Optional[float]
    impact_angry: Optional[float]
    impact_happy: Optional[float]
    impact_neutral: Optional[float]
    impact_sad: Optional[float]
    impact_surprised: Optional[float]
    dist_positive: Optional[float]
    dist_neutral: Optional[float]
    dist_negative: Optional[float]
    created_at: datetime


class QualityRecordListResponse(BaseModel):
    records: List[QualityRecordResponse]
    total: int


class EmployeeAnalysisRequest(BaseModel):
    user_id: int
    start_date: datetime
    end_date: datetime


class EmployeeAnalysisStats(BaseModel):
    total_calls: int
    avg_score: float
    score_distribution: dict
    emotion_distribution: dict
    avg_emotion_distribution: dict


class EmployeeAnalysisRecord(BaseModel):
    record_id: str
    upload_time: datetime
    duration: Optional[int] = None
    audio_title: Optional[str] = None
    dominant_emotion: str
    final_score: float
    score_level: str
    prob_angry: Optional[float] = None
    prob_happy: Optional[float] = None
    prob_neutral: Optional[float] = None
    prob_sad: Optional[float] = None
    prob_surprised: Optional[float] = None
    dist_positive: Optional[float] = None
    dist_neutral: Optional[float] = None
    dist_negative: Optional[float] = None


class EmployeeAnalysisResponse(BaseModel):
    user_id: int
    start_date: datetime
    end_date: datetime
    stats: EmployeeAnalysisStats
    records: List[EmployeeAnalysisRecord]


class EmployeeRankingRequest(BaseModel):
    start_date: datetime
    end_date: datetime


class EmployeeRankingItem(BaseModel):
    user_id: int
    username: str
    total_calls: int
    avg_score: float
    median_score: float
    min_score: float
    max_score: float
    failed_count: int
    pass_rate: float
    rank: int


class EmployeeRankingResponse(BaseModel):
    start_date: datetime
    end_date: datetime
    total_employees: int
    rankings: List[EmployeeRankingItem]
