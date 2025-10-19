from app.api.v1.schemas.user import EmploymentType

AGE_RULES = [
    (18, 25, 1),
    (26, 40, 3),
    (41, float('inf'), 2),
]

INCOME_RULES = [
    (10_000_00, 29_999_00, 1),
    (30_000_00, 49_999_00, 2),
    (50_000_00, float('inf'), 3),
]

EMPLOYMENT_RULES = {
    EmploymentType.freelance: 1,
    EmploymentType.full_time: 3,
}

PROPERTY_SCORE = 2
MIN_SCORE = 5

PRODUCT_SCORE_RULES = [
    (5, 6, 'MicroLoan'),
    (7, 8, 'QuickMoney'),
    (9, float('inf'), 'ConsumerLoan'),
]
