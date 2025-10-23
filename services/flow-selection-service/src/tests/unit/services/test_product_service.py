import pytest
from common.types.enums import FlowType


@pytest.mark.asyncio
async def test_get_pioneer_products(test_service, test_phone):
    test_service.repository.get_user_by_phone.return_value = None

    result = await test_service.get_products(test_phone)

    assert result.flow_type == FlowType.pioneer
    assert result.available_products is not None



@pytest.mark.asyncio
async def test_get_repeater_products(test_service, test_phone):
    test_service.repository.get_user_by_phone.return_value = test_phone

    result = await test_service.get_products(test_phone)

    assert result.flow_type == FlowType.repeater
    assert result.available_products is not None

