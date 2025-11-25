from enum import Enum


class StatusType(str, Enum):
    """Статусы кредитных записей."""

    open = 'open'
    closed = 'closed'


class FlowType(str, Enum):
    """Типы клиентских потоков для подбора продуктов."""

    repeater = 'repeater'
    pioneer = 'pioneer'


class ProductNameType(str, Enum):
    """Доступные кредитные продукты."""

    MicroLoan = 'MicroLoan'
    QuickMoney = 'QuickMoney'
    ConsumerLoan = 'ConsumerLoan'
    LoyaltyLoan = 'LoyaltyLoan'
    AdvantagePlus = 'AdvantagePlus'
    PrimeCredit = 'PrimeCredit'


class EmploymentType(str, Enum):
    """Типы занятости пользователя."""

    freelance = 'freelance'
    full_time = 'full_time'
    unemployed = 'unemployed'

class AntifraudDecisionType(str, Enum):
    passed = 'passed'
    rejected = 'rejected'