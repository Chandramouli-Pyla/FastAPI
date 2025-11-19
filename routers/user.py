from http import HTTPStatus

from fastapi import  Depends, HTTPException, Path, APIRouter
from typing import Annotated
from sqlalchemy.orm import Session
from starlette import status

from models.users import Users
from pydantics.passwordUpdateRequest import PasswordVerification
from responses import todoResponse
from responses.apiResponse import APIResponse
from pydantics.todoRequest import TodoRequest
from responses.todoResponse import TodoResponse
from models.todos import Todos
from database import SessionLocal
from responses.userCreatedResponse import UserCreatedResponse
from .auth import get_current_user, bcrypt_context

router = APIRouter(prefix='/user',tags=["User"])

def get_db():
    db= SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)] # Here "Depends" means depends on injection here
user_dependency = Annotated[dict, Depends(get_current_user)]


@router.get("/", status_code=status.HTTP_200_OK, response_model=UserCreatedResponse)
async def read_user(user:user_dependency,db:db_dependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="User not authenticated")
    user = db.query(Users).filter(user.get('id') == Users.id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")
    return user

@router.put("/update_password", status_code=status.HTTP_202_ACCEPTED)
async def update_password(user: user_dependency,db: db_dependency, password_verification: PasswordVerification):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="User not authenticated")
    # Get the user from DB
    db_user = db.query(Users).filter(Users.id == user.get("id")).first()
    if db_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    # Verify old password
    if not bcrypt_context.verify(password_verification.old_password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Old password is incorrect"
        )

    # Hash and update the new password
    db_user.hashed_password = bcrypt_context.hash(password_verification.new_password)
    db.commit()
    db.refresh(db_user)
    return {"message": "Password updated successfully"}
