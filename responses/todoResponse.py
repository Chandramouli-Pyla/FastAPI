from pydantic import BaseModel, ConfigDict


class TodoResponse(BaseModel):
    id: int
    title: str
    description: str
    priority: int
    complete: bool
    owner_id: int

    model_config = ConfigDict(from_attributes=True)