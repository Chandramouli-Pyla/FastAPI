from base64 import encode
from datetime import timedelta, datetime, timezone
from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException
from jose import jwt, JWTError
from passlib.context import CryptContext
from pydantic import BaseModel
from sqlalchemy.orm import Session
from starlette import status
from database import SessionLocal
from models.users import Users
from pydantics.createUserRequest import CreateUserRequest
from responses.apiResponse import APIResponse
from responses.userCreatedResponse import UserCreatedResponse
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer

from responses.userLoggedInResponse import UserLoggedInResponse

router=APIRouter(
    prefix='/auth',
    tags=["Auth"])

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = '9f2b4d5a7e8c1f3a6b0d4e5f7a8c1d2b3e4f6a7b8c9d0e1f2a3b4c5d6e7f8a9b'
ALGORITHM = 'HS256'
oauth2_bearer = OAuth2PasswordBearer(tokenUrl='/auth/token',scheme_name="Bearer")

class Token(BaseModel):
    access_token: str
    token_type: str

def get_db():
    db= SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
form_data_dependency = Annotated[OAuth2PasswordRequestForm, Depends()]

def get_authentication(username:str, password:str, db):
    user = db.query(Users).filter(Users.username == username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password, user.hashed_password):
        return False
    else:
        return user

def get_token_for_login(username:str, user_id:int, role:str, expires_delta:timedelta):
    encoder = {'sub': username, 'id': user_id, 'role': role}
    expires = datetime.now(timezone.utc) + expires_delta
    encoder.update({'exp': expires})
    return jwt.encode(encoder, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token: Annotated[str, Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get('sub')
        user_id: int = payload.get('id')
        user_role: str = payload.get('role')
        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail = "Could not validate credentails")
        return {'username': username,  'id':user_id, 'role':user_role}
    except JWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,
                            detail="Could not validate credentails")


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=APIResponse[UserCreatedResponse])
async def create_user(db:db_dependency, create_user_request: CreateUserRequest):
    created_user_model = Users(
        username=create_user_request.username,
        first_name=create_user_request.first_name,
        last_name=create_user_request.last_name,
        email=create_user_request.email,
        hashed_password=bcrypt_context.hash(create_user_request.password),
        role=create_user_request.role,
        is_active = create_user_request.is_active
    )
    db.add(created_user_model)
    db.commit()
    return APIResponse[UserCreatedResponse](
        status=status.HTTP_201_CREATED,
        message="User Created Successfully",
        data=created_user_model
    )

@router.post("/token", response_model=Token)
async def login_for_access_token(form_data: form_data_dependency, db:db_dependency):
    user = get_authentication(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,
                            detail="Could not validate credentails")
    token = get_token_for_login(user.username, user.id, user.role, timedelta(minutes=30))
    # user_response = UserLoggedInResponse(
    #     id=user.id,
    #     username=user.username,
    #     first_name=user.first_name,
    #     last_name=user.last_name,
    #     email=user.email,
    #     role=user.role,
    #     is_active=user.is_active,
    #     token=token
    # )
    return {
        "access_token": token,
        "token_type": 'bearer'
    }


@router.get("/all", response_model=APIResponse[List[UserCreatedResponse]])
async def all_users(db:db_dependency):
    users = db.query(Users).all()
    return APIResponse[List[UserCreatedResponse]](
        status=status.HTTP_200_OK,
        message = "Users fetched successfully",
        data= users
    )