from pydantic.generics import GenericModel
from typing import Generic, TypeVar

T = TypeVar("T")

class APIResponse(GenericModel, Generic[T]):
    status: int
    message: str
    data: T | None