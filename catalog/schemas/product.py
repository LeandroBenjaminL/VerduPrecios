"""API Documentation"""
from typing import Annotated, Literal
from pydantic import BaseModel, StringConstraints,BeforeValidator


def _normalize_category(value: object) -> object:
    """Strip whitespace and lowercase a category; leave non-strings untouched."""
    if isinstance(value, str):
        return value.strip().lower()
    return value


class Product(BaseModel):
    """API Contract for Fruits and Vegetables"""
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
    category: Annotated[Literal["fruta", "verdura"], BeforeValidator(_normalize_category)]

