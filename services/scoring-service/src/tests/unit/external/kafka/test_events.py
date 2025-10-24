
from app.external.kafka.events import EventFactory


def test_pioneer_event_format(test_user, test_product):
    event = EventFactory.pioneer_accepted(test_user, test_product)

    assert event['version'] == 1
    assert event['event'] == 'pioneer_accepted'
    assert 'loan_79123456789_' in event['history_entry']['loan_id']
    assert event['profile']['age'] == 26
