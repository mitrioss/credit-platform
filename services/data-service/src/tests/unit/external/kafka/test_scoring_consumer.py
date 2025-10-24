import pytest

from app.external.kafka.scoring_consumer import ScoringServiceConsumer


@pytest.mark.asyncio
async def test_consumer_handles_pioneer_message(mocker, kafka_config):
    mock_data_service = mocker.AsyncMock()
    consumer = ScoringServiceConsumer(kafka_config, mock_data_service)

    message = {
        'version': 1,
        'phone': '79990000001',
        'event': 'pioneer_accepted',
        'profile': {
            'age': 25,
            'monthly_income': 50000,
            'employment_type': 'full_time',
            'has_property': False,
        },
        'history_entry': {
            'loan_id': 'loan_1',
            'product_name': 'MicroLoan',
            'amount': 50000,
            'issue_date': '2025-10-24',
            'term_days': 30,
            'interest_rate_daily': '0.5',
            'status': 'open',
            'close_date': None,
        },
    }

    await consumer.handle_message(message)

    mock_data_service.create_or_update_user_data.assert_awaited_once()

@pytest.mark.asyncio
async def test_consumer_handles_repeater_message(mocker, kafka_config):
    mock_data_service = mocker.AsyncMock()
    consumer = ScoringServiceConsumer(kafka_config, mock_data_service)

    message = {
        'version': 1,
        'phone': '79990000001',
        'event': 'repeater_accepted',
        'history_entry': {
            'loan_id': 'loan_1',
            'product_name': 'MicroLoan',
            'amount': 50000,
            'issue_date': '2025-10-24',
            'term_days': 30,
            'interest_rate_daily': '0.5',
            'status': 'open',
            'close_date': None,
        },
    }

    await consumer.handle_message(message)

    mock_data_service.create_or_update_user_data.assert_awaited_once()

@pytest.mark.asyncio
async def test_consumer_ignores_wrong_version(mocker, mock_data_service, kafka_config):
    mock_data_service = mocker.AsyncMock()
    consumer = ScoringServiceConsumer(kafka_config, mock_data_service)

    message = {
        'version': 999,
        'event': 'pioneer_accepted',
        'phone': '79990000001'
    }

    await consumer.handle_message(message)

    mock_data_service.create_or_update_user_data.assert_not_called()
