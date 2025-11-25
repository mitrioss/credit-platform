from common.schemas.profile import Profile


async def test_get_profile_snapshot_success(
    async_test_client,
    real_snapshot_repository,
    test_phone,
    test_profile,
    test_loan_entry,
):
    response = await async_test_client.put(
        '/api/v1/user-data',
        json={
            'phone': test_phone,
            'profile': test_profile.model_dump(),
            'loan_entry': test_loan_entry.model_dump(mode='json'),
        },
    )
    assert response.status_code == 201


    resp = await async_test_client.get(
        f'/api/v1/loans/{test_loan_entry.loan_id}/profile-snapshot'
    )
    assert resp.status_code == 200

    data = resp.json()
    snapshot_profile = Profile(
        age=data['age'],
        monthly_income=data['monthly_income'],
        employment_type=data['employment_type'],
        has_property=data['has_property'],
    )

    assert data['loan_id'] == test_loan_entry.loan_id
    assert snapshot_profile == test_profile


    snapshot_orm = await real_snapshot_repository.get_snapshot_by_loan_id(
        test_loan_entry.loan_id
    )
    assert snapshot_orm is not None
    snapshot = Profile.model_validate(snapshot_orm, from_attributes=True)
    assert snapshot == test_profile



async def test_get_profile_snapshot_not_found(async_test_client):
    resp = await async_test_client.get(
        '/api/v1/loans/non-existing/profile-snapshot'
    )

    assert resp.status_code == 404
