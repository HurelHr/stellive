__doc__ = """
this module contains conversion functions of TAI.
TAI is International Atomic Time, which removes leap second from UTC.
"""

from stellive.core.time.format.formats import Julian
from stellive.core.time.common import TT_TAI_OFFSET
from stellive.core.source.times.iers.loader import *

class TAI:
    @staticmethod
    def to_TT(time: 'Julian') -> 'Julian':
        return Julian(time.days + TT_TAI_OFFSET)
    @staticmethod
    def to_UTC(time: 'Julian') -> Julian:
        # TODO: implement
        return Julian(time)