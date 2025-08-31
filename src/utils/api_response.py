from typing import Any, Optional, Generic, TypeVar
from pydantic import BaseModel
from pydantic.generics import GenericModel

T = TypeVar("T")

# 1. Strict response
class APIResponse(GenericModel, Generic[T]):
    message: str
    data: Optional[T] = None

# 2. Flexible response
class FlexibleAPIResponse(BaseModel):
    message: str
    data: dict[str, Any] | None = None
