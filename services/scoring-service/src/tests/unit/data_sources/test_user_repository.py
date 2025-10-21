def test_add_and_get_user(test_repo, test_user):
    test_repo.add_user(test_user)
    user_id = max(test_repo.data_user.keys())

    retrieved_user = test_repo.get_user_by_id(user_id)
    assert retrieved_user == test_user

def test_get_user_by_id_not_exists(test_repo):
    assert test_repo.get_user_by_id(999) is None

def test_get_user_by_phone(test_repo, test_user):
    phone = '79123456789'
    test_repo.add_user(test_user)

    retrieved_user = test_repo.get_user_by_phone(phone)
    assert retrieved_user == test_user

def test_get_user_by_phone_not_exists(test_repo):
    assert test_repo.get_user_by_phone('str') is None

def test_add_and_get_loan_record(test_repo, test_user, test_product):
    test_repo.add_user(test_user)
    test_repo.add_loan_record(test_user, test_product)

    user_id = max(test_repo.data_user.keys())
    user_phone = test_user.phone
    loan_record_by_id = test_repo.get_user_loan_records_by_user_id(user_id)
    loan_record_by_phone = test_repo.get_user_loan_records_by_phone(user_phone)


    assert loan_record_by_id == loan_record_by_phone
    assert len(loan_record_by_id) == 1
    assert loan_record_by_id[0].product_name == test_product.name
    assert loan_record_by_id[0].amount == test_product.max_amount
    assert loan_record_by_id[0].term_days == test_product.term_days
    assert loan_record_by_id[0].status == 'open'

def test_get_user_loan_records_by_user_id_not_exists(test_repo):
    assert test_repo.get_user_loan_records_by_user_id(999) == []

def test_get_user_loan_records_by_phone_not_exists(test_repo):
    assert test_repo.get_user_loan_records_by_phone('str') == []
