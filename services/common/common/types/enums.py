from enum import Enum


class StatusType(str, Enum):
    open = 'open'
    closed = 'closed'


class FlowType(str, Enum):
    repeater = 'repeater'
    pioneer = 'pioneer'


class ProductNameType(str, Enum):
    MicroLoan = 'MicroLoan',
    QuickMoney = 'QuickMoney',
    ConsumerLoan = 'ConsumerLoan',
    LoyaltyLoan = 'LoyaltyLoan',
    AdvantagePlus = 'AdvantagePlus',
    PrimeCredit = 'PrimeCredit'


class EmploymentType(str, Enum):
    freelance = 'freelance'
    full_time = 'full_time'
    jobless = 'jobless'