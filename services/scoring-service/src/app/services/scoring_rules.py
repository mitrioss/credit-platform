from app.api.v1.schemas.user import EmploymentType

AGE_RULES = [
    (18, 25, 1),
    (26, 40, 3),
    (41, float('inf'), 2),
]

INCOME_RULES = [
    (10_000 * 100, 29_999 * 100, 1),
    (30_000 * 100, 49_999 * 100, 2),
    (50_000 * 100, float('inf'), 3),
]

AMOUNT_RULES = [
    (0, 49_999 * 100, 1),
    (50_000 * 100, 99_999 * 100, 2),
    (100_000 * 100, float('inf'), 3),
]
PIONEER_PRODUCT_SCORE_RULES = [
    (5, 'MicroLoan'),
    (7, 'QuickMoney'),
    (9, 'ConsumerLoan'),
]

REPEATER_PRODUCT_SCORE_RULES = [
    (6, 'LoyaltyLoan'),
    (8, 'AdvantagePlus'),
    (10, 'PrimeCredit'),
]

EMPLOYMENT_RULES = {
    EmploymentType.freelance: 1,
    EmploymentType.full_time: 3,
}

PROPERTY_SCORE = 2
HISTORY_SCORE = 3
PIONEER_MIN_SCORE = 4
REPEATER_MIN_SCORE = 5
