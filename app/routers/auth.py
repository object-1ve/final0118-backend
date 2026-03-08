from fastapi import APIRouter, HTTPException, Depends, status
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.schemas import UserLogin, UserRegister, UserResponse, Token
from app.models.database_models import User
from app.core.database import get_db
from app.core.auth import verify_password, create_access_token, get_password_hash

# 定义+8小时的函数
def get_utc8_now():
    return datetime.utcnow() + timedelta(hours=8)

auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.post("/login", response_model=Token)
async def login(user_login: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == user_login.username).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not verify_password(user_login.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user.last_login = get_utc8_now()
    db.commit()

    access_token = create_access_token(data={"sub": user.username, "user_id": user.user_id, "role": user.role})

    user_response = UserResponse(
        user_id=user.user_id,
        username=user.username,
        role=user.role,
        last_login=user.last_login,
        created_at=user.created_at
    )

    return Token(access_token=access_token, token_type="bearer", user=user_response)


@auth_router.post("/register", response_model=UserResponse)
async def register(user_register: UserRegister, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.username == user_register.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在",
        )

    if user_register.role not in ["admin", "inspector", "agent"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的角色，必须是 admin、inspector 或 agent",
        )
    password_hash = get_password_hash(user_register.password)
    new_user = User(
        username=user_register.username,
        password_hash=password_hash,
        role=user_register.role,
        created_at=get_utc8_now()
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return UserResponse(
        user_id=new_user.user_id,
        username=new_user.username,
        role=new_user.role,
        last_login=new_user.last_login,
        created_at=new_user.created_at
    )
