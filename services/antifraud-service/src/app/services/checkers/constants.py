class ReasonMessage:
    # Base rules
    MIN_AGE = 'Age is below minimum threshold (min: {min_age})'
    MIN_INCOME = 'Monthly income is below minimum threshold (min: {min_income} RUB)'
    DISALLOWED_EMPLOYMENT = "Employment type '{emp}' is not allowed"

    # Pioneer
    ATTEMPTS_LIMIT = (
        'Daily application limit exceeded '
        '({attempts} applications in {window_hours} hours). Max: {max_attempts}'
    )
    PROPERTY_LOW_INCOME = (
        'Monthly income is below minimum threshold for property owners '
        '(min: {min_income} RUB)'
    )

    # Repeater
    OVERDUE = 'There is at least one overdue loan in credit history'
    OPEN_TOO_LONG = (
        'There are open loans exceeding maximum allowed duration '
        '(>{max_days} days)'
    )
    INCOME_JUMP = 'Income increased significantly (+{percent}%)'
    INCOME_DROP = 'Income decreased significantly (-{percent}%)'
    EMPLOYMENT_CHANGE = (
        "Employment status changed from '{from_}' to '{to}', which is risky"
    )
