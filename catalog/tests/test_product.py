"""not yet defined """
from catalog.schemas.product import Product
from pydantic import ValidationError

import pytest

def test_product_holds_name_and_category():
    """not yet defined """
    product = Product(name="papa", category="fruta")
    assert product.name == "papa"
    assert product.category == "fruta"

def  test_product_category_rejects_invalid_value():
    """Reject a category outside the Literal list."""
    with pytest.raises(ValidationError, match="Input should be 'fruta' or 'verdura'") as e:
        Product.model_validate({"name": "papa", "category":"heladera"})  
    assert e.value.errors()[0]["type"] == "literal_error"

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


def test_product_name_rejects_too_long_string():
    """Reject a name longer than 50 characters with string_too_long."""
    with pytest.raises(ValidationError, match="String should have at most 50 characters") as e:
        Product(name="x"*51, category="fruta")
    assert e.value.errors()[0]["type"] == "string_too_long"


def test_product_name_accepts_max_length_string():
    """Accept a name of exactly 50 characters without truncation."""
    product = Product(name="x"*50, category="fruta")
    assert product.name == "x" * 50

def test_product_rejects_missing_name():
    """Reject a product with no name, reporting missing at loc ('name',)."""
    with pytest.raises(ValidationError,match="Field required")as e:
        Product.model_validate({"category": "fruta",})
    assert e.value.errors()[0]["loc"] == ("name",)

def test_product_rejects_missing_category():
    """Reject a product with no category, reporting missing at loc ('category',)."""
    with pytest.raises(ValidationError,match="Field required")as e:
        Product.model_validate({"name": "papa",})
    assert e.value.errors()[0]["loc"] == ("category",)




def test_product_category_is_normalized():
    """Normalize category to its canonical form before validation."""
    product = Product.model_validate({"name": "papa", "category": "  fRuta  "})
    assert product.category == "fruta"
