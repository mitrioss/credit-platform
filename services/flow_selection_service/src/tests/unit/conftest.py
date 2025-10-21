from unittest.mock import MagicMock
from app.services.product_service import ProductService
import pytest

from app.data_sources.repositories.product_repository import (PIONEER_DEFAULT_PRODUCTS,
                                      REPEATER_DEFAULT_PRODUCTS,
                                      ProductRepository)


@pytest.fixture
def test_repo():
    return ProductRepository(pioneer_products=PIONEER_DEFAULT_PRODUCTS, repeater_products=REPEATER_DEFAULT_PRODUCTS)

@pytest.fixture
def test_phone():
    return '79123456789'

@pytest.fixture
def mock_repo():
    repo = MagicMock()
    repo.pioneer_products = PIONEER_DEFAULT_PRODUCTS
    repo.repeater_products = REPEATER_DEFAULT_PRODUCTS
    return repo

@pytest.fixture
def test_service(mock_repo):
    return ProductService(product_repository=mock_repo)