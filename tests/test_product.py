"""not yet defined """
from schemas.product import Product
from pydantic import ValidationError

import pytest

def test_product_holds_name_and_category():
    """not yet defined """
    product = Product(name="papa", category="fruta")
    assert product.name == "papa"
    assert product.category == "fruta"

def test1_invalid_category_is_rejected():
    """None"""
    with pytest.raises(ValidationError):
        Product(name= "papa", category="heladera")

def test_product_name_strips_surrounding_whitespace():
    """Normalize name to canonical form."""
    product = Product(name=" papa   ", category="fruta")
    assert product.name == "papa"
    assert product.category == "fruta"


def test_product_name_rejects_empty_string():
    """Reject empty product name with string_too_short."""
    with pytest.raises(ValidationError, match="String should have at least 1 character") as e:
        Product(name="", category="fruta")

    assert e.value.errors()[0]["type"] == "string_too_short"
