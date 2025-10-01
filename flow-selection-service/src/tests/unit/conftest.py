import pytest

from app.data_sources.product import DEFAULT_PRODUCTS, ProductRepository


@pytest.fixture
def test_repo():
    return ProductRepository(products=DEFAULT_PRODUCTS)

@pytest.fixture
def test_phone():
    return '79123456789'
