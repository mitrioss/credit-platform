
def test_add_user(test_repo, test_user):
    test_repo.add_user(test_user)

    assert test_repo.get_user_by_id(1) == test_user

def test_get_user_by_id_not_exists(test_repo):
        assert test_repo.get_user_by_id(999) is None
