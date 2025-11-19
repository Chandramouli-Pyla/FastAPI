from pydantic import BaseModel, ConfigDict


class UserCreatedResponse(BaseModel):
    id: int
    username: str
    first_name: str
    last_name: str
    email: str
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)