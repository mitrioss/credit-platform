from app.services.product import get_flow_for_phone


def test_new_client_is_pioneer(test_phone, test_repo):
    flow_type, _ = get_flow_for_phone(test_phone, test_repo)

    assert flow_type == 'pioneer'

def test_new_client_get_products(test_phone, test_repo):
    _, products = get_flow_for_phone(test_phone, test_repo)

    assert products == test_repo.get_products()

def test_repeat_client(test_phone, test_repo):
    test_repo.add_client(test_phone)

    flow_type, _e = get_flow_for_phone(test_phone, test_repo)

    assert flow_type == 'repeater'

def test_repeat_client_get_products(test_phone, test_repo):
    test_repo.add_client(test_phone)

    _, products = get_flow_for_phone(test_phone, test_repo)

    assert products == []

