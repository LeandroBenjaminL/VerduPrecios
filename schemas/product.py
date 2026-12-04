"""API Documentation"""
from typing import Annotated, Literal
from pydantic import BaseModel, StringConstraints


class Product(BaseModel):
    """API Contract for Fruits and Vegetables"""
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
    category: Literal["fruta", "verdura"]
