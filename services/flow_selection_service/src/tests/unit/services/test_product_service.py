from common.types.enums import FlowType


def test_get_pioneer_products(test_service, mock_repo, test_phone):
    mock_repo.get_user_by_phone.return_value = False

    result = test_service.get_products(test_phone)

    assert result.flow_type == FlowType.pioneer
    assert result.available_products is not None
    mock_repo.add_user.assert_called_once_with(test_phone)



def test_get_repeater_products(test_service, mock_repo, test_phone):
    mock_repo.get_user_by_phone.return_value = test_phone

    result = test_service.get_products(test_phone)

    assert result.flow_type == FlowType.repeater
    assert result.available_products is not None

    mock_repo.add_user.assert_not_called()
    mock_repo.add_user.assert_not_called()
    mock_repo.add_user.assert_not_called()
