from typing import Annotated

from pydantic import Field


PhoneStr =  Annotated[
        str,
        Field(
            min_length=11,
            max_length=11,
            pattern=r'^7\d{10}$',
            description='Номер телефона начиная с 7',  # noqa: RUF001
        ),
    ]
