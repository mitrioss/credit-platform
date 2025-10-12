import pytest
from app.data_sources.product import DEFAULT_PRODUCTS

def test_add_client(test_phone, test_repo):
    test_repo.add_client(test_phone)

    assert test_phone in test_repo.known_phones

def test_is_pioneer(test_phone, test_repo):
    assert test_repo.is_pioneer(test_phone)

def test_get_products(test_repo):
    assert test_repo.get_products() == DEFAULT_PRODUCTS
