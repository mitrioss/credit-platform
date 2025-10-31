import pytest
from common.types.enums import FlowType


@pytest.mark.asyncio
async def test_get_products_returns_data(
    product_service,
    mock_product_repo,
    sample_products
):
    mock_product_repo.get_products.return_value = sample_products

    result = await product_service.get_products()

    mock_product_repo.get_products.assert_awaited_once_with(None)
    assert result == sample_products
    assert len(result) == 2


@pytest.mark.asyncio
async def test_get_products_with_flow_type(
    product_service,
    mock_product_repo,
    sample_products
):
    """Проверяет, что сервис передает flow_type в репозиторий."""
    mock_product_repo.get_products.return_value = [sample_products[0]]

    result = await product_service.get_products(FlowType.pioneer)

    mock_product_repo.get_products.assert_awaited_once_with(FlowType.pioneer)
    assert result == [sample_products[0]]


@pytest.mark.asyncio
async def test_get_products_empty_list(product_service, mock_product_repo):
    """Проверяет, что сервис корректно обрабатывает пустой результат."""
    mock_product_repo.get_products.return_value = []

    result = await product_service.get_products()

    mock_product_repo.get_products.assert_awaited_once_with(None)
    assert result == []
