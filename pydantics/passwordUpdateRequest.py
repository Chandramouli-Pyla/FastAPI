from pydantic import BaseModel, Field


class PasswordVerification(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6,max_length=12)