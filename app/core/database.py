from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Enum, Text, Numeric, ForeignKey, UniqueConstraint, LargeBinary
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime, timedelta

# 定义+8小时的函数
def get_utc8_now():
    return datetime.utcnow() + timedelta(hours=8)
from app.core.config import settings

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    user_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum('admin', 'inspector', 'agent', name='user_role'), default='agent', nullable=False)
    last_login = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=get_utc8_now, nullable=False)


class CallRecord(Base):
    __tablename__ = "call_records"
    record_id = Column(String(128), primary_key=True)
    user_id = Column(Integer, nullable=False, index=True)
    upload_time = Column(DateTime, nullable=False)
    duration = Column(Integer, nullable=True, comment='通话时长(秒)')
    audio = Column(String(255), nullable=True, comment='音频文件路径')
    audio_title = Column(String(255), nullable=True, comment='音频文件名')
    audio_size = Column(String(255), nullable=True, comment='音频文件大小')


class CustomerServiceQualityRecord(Base):
    __tablename__ = "customer_service_quality_records"
    id = Column(Integer, primary_key=True, autoincrement=True, comment='主键ID')
    call_record_id = Column(String(128), nullable=True, comment='关联通话记录ID')
    audio_file_path = Column(String(512), nullable=False, comment='音频文件完整路径')
    dominant_emotion = Column(String(20), nullable=False, comment='主导情感(ANGRY/HAPPY/NEUTRAL/SAD/SURPRISED)')
    final_score = Column(Numeric(5, 2), nullable=False, comment='最终得分 (0-100)')
    score_level = Column(String(1), nullable=False, comment='评分等级 (A-E)')
    base_score = Column(Numeric(5, 2), nullable=False, default=60.00, comment='计算基准分')
    adjustment_score = Column(Numeric(5, 2), nullable=False, comment='情感调节分总计')
    prob_angry = Column(Numeric(5, 4), nullable=False, default=0.0000, comment='愤怒概率 (0-1)')
    prob_happy = Column(Numeric(5, 4), nullable=False, default=0.0000, comment='开心概率 (0-1)')
    prob_neutral = Column(Numeric(5, 4), nullable=False, default=0.0000, comment='中性概率 (0-1)')
    prob_sad = Column(Numeric(5, 4), nullable=False, default=0.0000, comment='悲伤概率 (0-1)')
    prob_surprised = Column(Numeric(5, 4), nullable=False, default=0.0000, comment='惊讶概率 (0-1)')
    impact_angry = Column(Numeric(5, 2), nullable=False, default=0.00, comment='愤怒影响系数')
    impact_happy = Column(Numeric(5, 2), nullable=False, default=0.00, comment='开心影响系数')
    impact_neutral = Column(Numeric(5, 2), nullable=False, default=0.00, comment='中性影响系数')
    impact_sad = Column(Numeric(5, 2), nullable=False, default=0.00, comment='悲伤影响系数')
    impact_surprised = Column(Numeric(5, 2), nullable=False, default=0.00, comment='惊讶影响系数')
    dist_positive = Column(Numeric(5, 2), nullable=False, default=0.00, comment='积极情绪占比(%)')
    dist_neutral = Column(Numeric(5, 2), nullable=False, default=0.00, comment='中立情绪占比(%)')
    dist_negative = Column(Numeric(5, 2), nullable=False, default=0.00, comment='消极情绪占比(%)')
    created_at = Column(DateTime, default=get_utc8_now, nullable=False, comment='检测时间')


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
