from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import List
from app.models.schemas import UserResponse, UserUpdate, UserListResponse
from app.models.database_models import User
from app.core.database import get_db
from app.core.auth import get_current_user, require_admin

user_router = APIRouter(prefix="/users", tags=["users"])


@user_router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.user_id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )

    return UserResponse(
        user_id=user.user_id,
        username=user.username,
        role=user.role,
        last_login=user.last_login,
        created_at=user.created_at
    )


@user_router.get("/", response_model=UserListResponse)
async def get_all_users(current_user: dict = Depends(require_admin), db: Session = Depends(get_db)):
    users = db.query(User).all()

    user_responses = []
    for user in users:
        user_responses.append(UserResponse(
            user_id=user.user_id,
            username=user.username,
            role=user.role,
            last_login=user.last_login,
            created_at=user.created_at
        ))

    return UserListResponse(users=user_responses, total=len(users))


@user_router.put("/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    user = db.query(User).filter(User.user_id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    
    if user_update.username:
        existing_user = db.query(User).filter(User.username == user_update.username, User.user_id != user_id).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在",
            )
        user.username = user_update.username
    
    if user_update.password:
        from app.core.auth import get_password_hash, verify_password
        
        if not user_update.old_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="修改密码时必须提供旧密码",
            )
        
        if not verify_password(user_update.old_password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="旧密码错误",
            )
        
        user.password_hash = get_password_hash(user_update.password)
    
    if user_update.role:
        if current_user.get("role") != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="只有管理员才能修改用户角色"
            )
        if user_update.role not in ["admin", "inspector", "agent"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="无效的角色，必须是 admin、inspector 或 agent"
            )
        user.role = user_update.role
    
    db.commit()
    db.refresh(user)
    
    return UserResponse(
        user_id=user.user_id,
        username=user.username,
        role=user.role,
        last_login=user.last_login,
        created_at=user.created_at
    )


@user_router.delete("/{user_id}")
async def delete_user(user_id: int, db: Session = Depends(get_db), current_user: dict = Depends(require_admin)):
    user = db.query(User).filter(User.user_id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )

    db.delete(user)
    db.commit()

    return {"message": "用户删除成功"}
