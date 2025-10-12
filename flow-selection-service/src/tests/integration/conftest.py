import pytest
from app.data_sources.product import ProductRepository, DEFAULT_PRODUCTS


test_product_repository = ProductRepository(products=DEFAULT_PRODUCTS)

@pytest.fixture(scope="function", autouse=True)
def reset_product_repository():
    yield
    test_product_repository.known_phones.clear()
    test_product_repository.products = list(DEFAULT_PRODUCTS)

@pytest.fixture
def repeater_client():
    phone = '79123456789'
    test_product_repository.known_phones.add(phone)
    return phone

@pytest.fixture
def expected_products():
    return [
        {
            "name": p.name,
            "max_amount": p.max_amount,
            "term_days": p.term_days,
            "interest_rate_daily": str(p.interest_rate_daily),
        }
        for p in DEFAULT_PRODUCTS
    ]