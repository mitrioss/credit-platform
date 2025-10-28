import pytest
from fastapi.testclient import TestClient

from app.api.v1.routers.product import get_product_repository
from app.data_sources.repositories.product_repository import (
    PIONEER_DEFAULT_PRODUCTS,
    REPEATER_DEFAULT_PRODUCTS,
    ProductRepository,
)
from app.service import app


@pytest.fixture
def test_repo():
    test_product_repository = ProductRepository(
        pioneer_products=PIONEER_DEFAULT_PRODUCTS,
        repeater_products=REPEATER_DEFAULT_PRODUCTS
        )
    return test_product_repository

@pytest.fixture
def test_client(test_repo):
    app.dependency_overrides[get_product_repository] = lambda: test_repo

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()

@pytest.fixture
def pioneer_expected_products():
    return [
        {
            'name': p.name,
            'max_amount': p.max_amount,
            'term_days': p.term_days,
            'interest_rate_daily': str(p.interest_rate_daily),
        }
        for p in PIONEER_DEFAULT_PRODUCTS
    ]

@pytest.fixture
def repeater_expected_products():
    return [
        {
            'name': p.name,
            'max_amount': p.max_amount,
            'term_days': p.term_days,
            'interest_rate_daily': str(p.interest_rate_daily),
        }
        for p in REPEATER_DEFAULT_PRODUCTS
    ]

