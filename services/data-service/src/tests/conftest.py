from datetime import date

import pytest
import pytest_asyncio
from common.types.enums import EmploymentType, ProductNameType, StatusType
from httpx import ASGITransport, AsyncClient

from app.api.v1.routers.data_router import get_data_repository
from app.api.v1.schemas.loan_entry import LoanEntry, LoanEntryUpdate
from app.api.v1.schemas.profile import Profile
from app.data_sources.repositories.data_repository import DataRepository
from app.service import app
from app.services.data_service import DataService


@pytest.fixture
def test_repo():
    return DataRepository()

@pytest.fixture
def mock_repo(mocker):
    return mocker.AsyncMock()

@pytest.fixture
def test_service(mock_repo):
    return DataService(data_repository=mock_repo)

@pytest_asyncio.fixture
async def test_client(test_repo):
    app.dependency_overrides[get_data_repository] = lambda: test_repo

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url='http://test') as client:
        yield client

    app.dependency_overrides.clear()

@pytest.fixture
def test_phone():
    return '79123456789'

@pytest.fixture
def test_profile():
    return Profile(
        age=28,
        monthly_income=10_000_00,
        employment_type=EmploymentType.full_time,
        has_property=True
    )

@pytest.fixture
def test_profile_updated():
    return Profile(
        age=30,
        monthly_income=12_000_00,
        employment_type=EmploymentType.freelance,
        has_property=False
    )

@pytest.fixture
def test_loan_entry():
    return LoanEntry(
        loan_id='loan_20250915_001',
        product_name=ProductNameType.MicroLoan,
        amount=50_000_00,
        issue_date=date(2025, 9, 15),
        term_days=30,
        status=StatusType.open,
        close_date=None
    )

@pytest.fixture
def test_loan_entry_updated():
    return LoanEntryUpdate(
        loan_id='loan_20250915_001',
        status=StatusType.closed,
        close_date=date(2025, 10, 10)
    )
