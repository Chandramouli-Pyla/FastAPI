from pydantic import BaseModel, ConfigDict


class UserLoggedInResponse(BaseModel):
    id: int
    username: str
    first_name: str
    last_name: str
    email: str
    role: str
    is_active: bool
    token: str

    model_config = ConfigDict(from_attributes=True)