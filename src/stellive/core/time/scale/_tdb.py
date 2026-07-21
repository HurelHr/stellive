__doc__ = """
this module contains conversion functions of TDB.
TDB is Barycentric Dynamical Time, which consider general relevent theorm between earth and barycenter of solarsystem.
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

class TDB(NASA_DELTA_T_OPTION):
    @classmethod
    def to_UTC(cls, time: 'Julian') -> 'Julian':
        tt: 'Julian' = cls.to_TT(time)
        dT: 'Decimal' = nasa_delta_t(tt.Gregorian, cls.USE_NASA_POLYNOMIAL_DELTA_T)
        return Julian(tt.days - dT)
    @classmethod
    def to_TAI(cls, time: 'Julian') -> 'Julian':
        tt: 'Julian' = cls.to_TT(time)
        return Julian(tt.days - TT_TAI_OFFSET)
    @staticmethod
    def to_TT(time: 'Julian') -> 'Julian':
        # TODO: implement
        return Julian(time)