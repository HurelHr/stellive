__doc__ = """
this module contains conversion functions of TT(or, TDT).
TT is Terrestrial Time or Terrestrial Dynamical Time, which repersent true rotation of earth.
"""

from typing import TYPE_CHECKING

from stellive.core.time.format.formats import Julian
from stellive.core.time.common import (
    TT_TAI_OFFSET,
    nasa_delta_t,
    NASA_DELTA_T_OPTION
)

if TYPE_CHECKING:
    from decimal import Decimal

class TT(NASA_DELTA_T_OPTION):
    @classmethod
    def to_UT1(cls, time: 'Julian') -> 'Julian':
        dT: 'Decimal' = nasa_delta_t(time.Gregorian, cls.USE_NASA_POLYNOMIAL_DELTA_T)
        return Julian(time.days - dT)
    @classmethod
    def to_UTC(cls, time: 'Julian') -> 'Julian':
        return cls.to_UTC(time)
    @staticmethod
    def to_TAI(time: 'Julian') -> 'Julian':
        return Julian(time.days - TT_TAI_OFFSET)
    @staticmethod
    def to_TDB(time: 'Julian') -> 'Julian':
        return Julian(time)