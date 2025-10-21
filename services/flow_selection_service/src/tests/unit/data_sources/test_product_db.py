from app.data_sources.repositories.product_repository import (PIONEER_DEFAULT_PRODUCTS,
                                      REPEATER_DEFAULT_PRODUCTS)


def test_add_user(test_phone, test_repo):
    test_repo.add_user(test_phone)

    assert test_phone in test_repo.known_phones

def test_get_pioneer_products(test_repo):
    assert test_repo.get_pioneer_products() == PIONEER_DEFAULT_PRODUCTS

def test_get_repeater_products(test_repo):
    assert test_repo.get_repeater_products() == REPEATER_DEFAULT_PRODUCTS
