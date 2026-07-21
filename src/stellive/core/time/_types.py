__doc__ = """
this module contains common constants or options for time module.
"""

from typing import (
    Union,
    TypeAlias
)
from decimal import Decimal
from enum import (
    StrEnum,
    auto
)

from stellive.core.time.format.base import JulianBase
from stellive.core.time.format.formats import (
    Julian,
    Gregorian
)

JulianAble: 'TypeAlias' = Union[int, float, str, Decimal, Julian, Gregorian, JulianBase]

class TimeScale(StrEnum):
    UTC = auto()
    UT1 = auto()
    TAI = auto()
    TT = auto()
    TDB = auto()
    NONE = auto()