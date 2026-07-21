__doc__ = """
this module contains highly abstracted time component.
end-user interface.

TimeTypes is a type that given Time instance has a time data which chronograph uses.
following 5 chronographs are allowed:
    - UTC
    - UT1
    - TAI
    - TT
    - TDB
"""

from stellive.core.time.format.formats import (
    Gregorian,
    Julian
)
from stellive.core.time._types import (
    TimeScale
)
from stellive.core.time.scale._tai import TAI
from stellive.core.time.scale._tdb import TDB
from stellive.core.time.scale._tt import TT
from stellive.core.time.scale._ut1 import UT1
from stellive.core.time.scale._utc import UTC

class EmptyTimeError(Exception):
    pass

class Time:
    __slots__ = ('gregorian', 'julian', 'timeType')
    def __init__(self, *args, **kwargs) -> None:
        self.timeType: 'TimeScale' = TimeScale.NONE
        self.gregorian: 'Gregorian' = Gregorian()
        self.julian: 'Julian' = Julian()

    @property
    def UT1(self) -> 'Time':
        if hasattr(self, 'gregorian'):
            self.julian = self.gregorian.Julian
        elif not hasattr(self, 'julian'):
            raise EmptyTimeError(f'failed to convert ut1 from {self.timeType}. both julian and gregorian date is not initialized.')
        match self.timeType:
            case TimeScale.UT1:
                return Time(julian=self.julian, tType=TimeScale.UT1)
            case TimeScale.UTC:
                ut1Time: 'Julian' = UTC.to_UT1(self.julian)
                return Time(julian=ut1Time, tType=TimeScale.UT1)
            case TimeScale.TAI:
                utcTime: 'Julian' = TAI.to_UTC(self.julian)
                ut1Time = UTC.to_UT1(utcTime)
                return Time(julian=ut1Time, tType=TimeScale.UT1)
            case TimeScale.TT:
                ut1Time = TT.to_UT1(self.julian)
                return Time(julian=ut1Time, tType=TimeScale.UT1)
            case TimeScale.TDB:
                utcTime = TDB.to_UTC(self.julian)
                ut1Time = UTC.to_UT1(utcTime)
                return Time(julian=ut1Time, tType=TimeScale.UT1)
            case TimeScale.NONE:
                return self
            case _:
                raise ValueError()
    @property
    def UTC(self) -> 'Time':
        if hasattr(self, 'gregorian'):
            self.julian = self.gregorian.Julian
        elif not hasattr(self, 'julian'):
            raise EmptyTimeError(f'failed to convert utc from {self.timeType}. both julian and gregorian date is not initialized.')
        match self.timeType:
            case TimeScale.UTC:
                return Time(julian=self.julian, tType=TimeScale.UTC)
            case TimeScale.UT1:
                utcTime: 'Julian' = UT1.to_UTC(self.julian)
                return Time(julian=utcTime, tType=TimeScale.UTC)
            case TimeScale.TAI:
                utcTime = TAI.to_UTC(self.julian)
                return Time(julian=utcTime, tType=TimeScale.UTC)
            case TimeScale.TT:
                utcTime = TT.to_UTC(self.julian)
                return Time(julian=utcTime, tType=TimeScale.UTC)
            case TimeScale.TDB:
                utcTime = TDB.to_UTC(self.julian)
                return Time(julian=utcTime, tType=TimeScale.UTC)
            case TimeScale.NONE:
                return self
            case _:
                raise ValueError()
    @property
    def TAI(self) -> 'Time':
        if hasattr(self, 'gregorian'):
            self.julian = self.gregorian.Julian
        elif not hasattr(self, 'julian'):
            raise EmptyTimeError(f'failed to convert tai from {self.timeType}. both julian and gregorian date is not initialized.')
        match self.timeType:
            case TimeScale.TAI:
                return Time(julian=self.julian, tType=TimeScale.TAI)
            case TimeScale.UT1:
                utcTime: 'Julian' = UT1.to_UTC(self.julian)
                taiTime: 'Julian' = UTC.to_TAI(utcTime)
                return Time(julian=taiTime, tType=TimeScale.TAI)
            case TimeScale.UTC:
                taiTime = UTC.to_TAI(self.julian)
                return Time(julian=taiTime, tType=TimeScale.TAI)
            case TimeScale.TT:
                taiTime = TT.to_TAI(self.julian)
                return Time(julian=taiTime, tType=TimeScale.TAI)
            case TimeScale.TDB:
                taiTime = TDB.to_TAI(self.julian)
                return Time(julian=taiTime, tType=TimeScale.TAI)
            case TimeScale.NONE:
                return self
            case _:
                raise ValueError()
    @property
    def TT(self) -> 'Time':
        if hasattr(self, 'gregorian'):
            self.julian = self.gregorian.Julian
        elif not hasattr(self, 'julian'):
            raise EmptyTimeError(f'failed to convert tt from {self.timeType}. both julian and gregorian date is not initialized.')
        match self.timeType:
            case TimeScale.TT:
                return Time(julian=self.julian, tType=TimeScale.TT)
            case TimeScale.UT1:
                utcTime: 'Julian' = UT1.to_UTC(self.julian)
                ttTime: 'Julian' = UTC.to_TT(utcTime)
                return Time(julian=ttTime, tType=TimeScale.TT)
            case TimeScale.UTC:
                ttTime = UTC.to_TT(self.julian)
                return Time(julian=ttTime, tType=TimeScale.TT)
            case TimeScale.TAI:
                ttTime = TAI.to_TT(self.julian)
                return Time(julian=ttTime, tType=TimeScale.TT)
            case TimeScale.TDB:
                ttTime = TDB.to_TT(self.julian)
                return Time(julian=ttTime, tType=TimeScale.TT)
            case TimeScale.NONE:
                return self
            case _:
                raise ValueError()
    @property
    def TDB(self) -> 'Time':
        if hasattr(self, 'gregorian'):
            self.julian = self.gregorian.Julian
        elif not hasattr(self, 'julian'):
            raise EmptyTimeError(f'failed to convert tai from {self.timeType}. both julian and gregorian date is not initialized.')
        match self.timeType:
            case TimeScale.TDB:
                return Time(julian=self.julian, tType=TimeScale.TDB)
            case TimeScale.UT1:
                ttTime: 'Julian' = UT1.to_TT(self.julian)
                tdbTime: 'Julian' = TT.to_TDB(ttTime)
                return Time(julian=tdbTime, tType=TimeScale.TDB)
            case TimeScale.UTC:
                ttTime = UTC.to_TT(self.julian)
                tdbTime = TT.to_TDB(ttTime)
                return Time(julian=tdbTime, tType=TimeScale.TDB)
            case TimeScale.TT:
                tdbTime = TT.to_TDB(self.julian)
                return Time(julian=tdbTime, tType=TimeScale.TDB)
            case TimeScale.TAI:
                ttTime = TAI.to_TT(self.julian)
                tdbTime = TT.to_TDB(ttTime)
                return Time(julian=tdbTime, tType=TimeScale.TDB)
            case TimeScale.NONE:
                return self
            case _:
                raise ValueError()