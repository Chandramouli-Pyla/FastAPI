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


router = APIRouter(tags=["Todos"])

def get_db():
    db= SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)] # Here "Depends" means depends on injection here
user_dependency = Annotated[dict, Depends(get_current_user)]
@router.get("/", status_code=status.HTTP_200_OK)
async def read_by_user_id(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail="User Authentication Failed")
    return db.query(Todos).filter(Todos.owner_id == user.get('id')).all()


@router.get("/todos/{todo_id}", status_code=status.HTTP_200_OK)
async def read_todo(user:user_dependency, db: db_dependency, todo_id:int=Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=401, detail="User Authentication Failed")
    res= (db.query(Todos).filter(Todos.id == todo_id)\
          .filter(Todos.owner_id == user.get('id')).all())
    if res is not None:
        return res
    raise HTTPException(status_code=404, detail="Not Found")


@router.post("/todo", status_code=status.HTTP_201_CREATED, response_model=APIResponse[TodoResponse])
async def create_todo(user: user_dependency,
                      db: db_dependency,
                      todo: TodoRequest):
    print(user.get('username'))
    if user is None:
        raise HTTPException(status_code=401, detail="User Authentication Failed")
    new_todo = Todos(**todo.model_dump(), owner_id = user.get('id')) #here is model_dump acts as a dictionary previously used dict but it was depricated
    db.add(new_todo)
    db.commit()
    db.refresh(new_todo) #optional (No need of it but I created for refresh the db and add it into the table
    return APIResponse[TodoResponse](
        status=status.HTTP_201_CREATED,
        message="Todo Created Successfully",
        data=new_todo
    )


@router.put("/todo/{todo_id}", status_code=status.HTTP_202_ACCEPTED, response_model=TodoResponse)
async def update_todo(user: user_dependency, db:db_dependency, todo_id:int, todo:TodoRequest):
    if user is None:
        raise HTTPException(status_code=401, detail="User Authentication Failed")
    update_todo = db.query(Todos).filter(Todos.id == todo_id)\
        .filter(user.get('id')==Todos.owner_id).first()
    if update_todo is None:
        raise HTTPException(status_code=404, detail="Todo Not Found")
    update_todo.title = todo.title
    update_todo.description = todo.description
    update_todo.complete = todo.complete
    update_todo.priority = todo.priority
    db.add(update_todo)
    db.commit()
    return update_todo


@router.delete("/todo/{todo_id}", status_code=status.HTTP_200_OK)
async def delete_todo(user: user_dependency, db: db_dependency, todo_id: int):
    if user is None:
        raise HTTPException(status_code=401, detail="User Authentication Failed")
    existed=db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get('id')).first()
    if existed is None:
        raise HTTPException(status_code=404, detail="Todo Id Not Found")
    else:
        db.delete(existed)
        db.commit()
        return "Deleted Successfully"