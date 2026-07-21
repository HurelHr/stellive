__doc__ = """
this module contains conversion functions of UT1.
UT1 is Universal Time 1, which repersent rotated angle on earth surface.
"""

from stellive.core.time.format.formats import Julian
from stellive.core.time.common import (
    NASA_DELTA_T_OPTION,
    nasa_delta_t
)

class UT1(NASA_DELTA_T_OPTION):
    @staticmethod
    def to_UTC(time: 'Julian') -> 'Julian':
        # TODO: implement
        return Julian(time)
    @classmethod
    def to_TT(cls, time: 'Julian') -> 'Julian':
        dT = nasa_delta_t(time.Gregorian, cls.USE_NASA_POLYNOMIAL_DELTA_T)
        return Julian(time.days - dT)