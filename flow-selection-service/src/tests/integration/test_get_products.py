import pytest
from fastapi.testclient import TestClient
from app.service import app
from app.data_sources.product import product_repository, DEFAULT_PRODUCTS


client = TestClient(app)

def test_pioneer_client(expected_products):
    phone = '79123456789'
    
    response = client.post('/api/v1/products/', json={'phone': phone})
    data = response.json()

    assert response.status_code == 200
    assert data['flow_type'] == 'pioneer'
    assert data['available_products'] == expected_products

def test_new_client_get_flow(repeater_client):
    phone = repeater_client


    response = client.post('/api/v1/products/', json={'phone': phone})
    data = response.json()

    assert response.status_code == 200
    assert data['flow_type'] == 'repeater'
    assert data['available_products'] == []

@pytest.mark.parametrize('phone', [
    '',
    '19123456789',
    '9123456789',
    '791234567890',
    '7qwertyuiop'
])
def test_invalid_phones(phone):
    response = client.post('/api/v1/products/', json={'phone': phone})

    assert response.status_code == 422
