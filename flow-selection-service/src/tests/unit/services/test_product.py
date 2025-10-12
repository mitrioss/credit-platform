import pytest
from app.services.product import get_flow_for_phone


def test_new_client_is_pioneer(test_phone, test_repo):
    response = get_flow_for_phone(test_phone, test_repo)

    assert response.flow_type == "pioneer" 

def test_new_client_get_products(test_phone, test_repo):
    response = get_flow_for_phone(test_phone, test_repo)

    assert response.available_products == test_repo.get_products()

def test_new_client_add_phone(test_phone, test_repo):
    get_flow_for_phone(test_phone, test_repo)
    
    assert test_phone in test_repo.known_phones


def test_repeat_client(test_phone, test_repo):
    test_repo.add_client(test_phone)

    response = get_flow_for_phone(test_phone, test_repo)
    
    assert response.flow_type == "repeater"

def test_repeat_client_get_products(test_phone, test_repo):
    test_repo.add_client(test_phone)
    
    response = get_flow_for_phone(test_phone, test_repo)

    assert response.available_products == []

