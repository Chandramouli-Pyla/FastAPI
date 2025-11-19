from fastapi import  Depends, HTTPException, Path, APIRouter
from typing import Annotated
from sqlalchemy.orm import Session
from starlette import status

from responses import todoResponse
from responses.apiResponse import APIResponse
from pydantics.todoRequest import TodoRequest
from responses.todoResponse import TodoResponse
from models.todos import Todos
from database import SessionLocal
from .auth import get_current_user


router = APIRouter(prefix='/admin',tags=["Admin"])

def get_db():
    db= SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)] # Here "Depends" means depends on injection here
user_dependency = Annotated[dict, Depends(get_current_user)]


@router.get("/todos", status_code=status.HTTP_200_OK)
async def read_all(user:user_dependency, db:db_dependency):
    if user is not None and user.get('role').casefold() == "admin".casefold():
        return db.query(Todos).all()
    else:
        if user is not None and user.get("role").casefold() == "user".casefold():
            return db.query(Todos).filter(Todos.owner_id == user.get("id")).all()
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")

@router.delete("/todos/{todo_id}", status_code=status.HTTP_202_ACCEPTED)
async def delete_todo(user:user_dependency, db:db_dependency, todo_id:int = Path(gt=0)):
    if user is None or user.get('role').casefold() != "admin".casefold():
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Admins only...")
    todo_model = db.query(Todos).filter(Todos.id == todo_id).first()
    if todo_model is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    db.query(Todos).filter(Todos.id == todo_id).delete()
    db.commit()
    return "Successfully Deleted"
