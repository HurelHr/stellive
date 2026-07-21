__doc__ = """
this module contains conversion functions of UTC.
UTC is Coordinated Universal Time, which is commonly used for our actibity.
UTC commonly used on the earth.
"""

from typing import TYPE_CHECKING

from stellive.core.time.format.formats import Julian
from stellive.core.time.common import (
    nasa_delta_t,
    NASA_DELTA_T_OPTION
)
from stellive.core.source.times.iers.loader import *

if TYPE_CHECKING:
    from decimal import Decimal

class UTC(NASA_DELTA_T_OPTION):
    @staticmethod
    def to_UT1(time: 'Julian') -> 'Julian':
        # TODO: implement
        return Julian(time)
    @staticmethod
    def to_TAI(time: 'Julian') -> 'Julian':
        # TODO: implement
        return Julian(time)
    @classmethod
    def to_TT(cls, time: 'Julian') -> 'Julian':
        dT: 'Decimal' = nasa_delta_t(time.Gregorian, cls.USE_NASA_POLYNOMIAL_DELTA_T)
        return Julian(time.days + dT)