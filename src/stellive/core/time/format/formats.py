__doc__ = """
this module contains time formats:
    Gregorian, Julian

Gregorian is a format that calculate the time with given domain: year, month, day and hour, minute, second
Julilan is a format that calculate the time using only days - that passed from B.C. 4713 01 Jan, 12:00:00

since Julian us continous data, most astronomic domains are use Julian days instead of Gregorian date.
in this project, we decide to use Julian days for most of methods, Gregorian is limited use only for display to user.
"""

from typing import (
    Any,
    TypeVar,
    overload,
    Union,
)
from decimal import Decimal

from stellive.core.common.math.decimal_tools import normalize_decimal_type
from stellive.utils.exceptions import type_exception

from stellive.core.time._types import JulianAble
from stellive.core.time.format.base import (
    GregorianBase,
    JulianBase
)
from stellive.core.time.format.formatter import TimeFormat

NumericTypes = TypeVar('NumericTypes', str, int, float, Decimal)

class FormatConversion:
    _JULIAN_12HOUR_OFFSET = Decimal('0.5')
    """The Julian day starts at noon (12:00 UTC) on BC 4713-01-01(-4712.01.01)"""
    _GREGORY_REFORM_JULIAN_OFFSET = Decimal('1867216.25')
    """this number is adjusted to make the leap year calculation simple."""
    _GREGORY_MONTH_RATIO = Decimal('30.6')
    """The average number of days in a month in the Gregorian calendar, which is 365.2425 days per year / 12 months = 30.436875 days per month, but we use 30.6 to simplify the calculation."""
    JULIAN_EPOCH = Decimal(1721029)
    """days from BC 4713-01-01 12:00:00(-4712.01.01) to AD 0001-01-01 12:00:00"""
    J2000_EPOCH = Decimal('2451545.0')
    """days from BC 4713-01-01 12:00:00(-4712.01.01) to AD 2000-01-01 12:00:00"""
    MJD_EPOCH = Decimal('2400000.5')
    """days from BC 4713-01-01 12:00:00(-4712.01.01) to AD 1858-11-17 00:00:00"""
    JULIAN_CENTURY_DAYS = Decimal(36525)
    """Days for 100 Julian years"""
    JULIAN_THOUSAND_DAYS = Decimal(365250)
    """Days for 1000 Julian years"""
    GREGORY_YEAR_DAYS = Decimal('365.2425')
    """average number of days in a year in the Gregorian calendar, which is 365.2425 days per year."""
    GREGORY_CENTURY_DAYS = Decimal('36524.25')
    """average number of days in a century in the Gregorian calendar, which is 365.2425 days per year * 100 years = 36524.25 days."""
    JULIAN_YEAR_DAYS = Decimal('365.25')
    """The number of days in a year in the Julian calendar, which is 365.25 days per year."""
    DAY_IN_HOURS = Decimal(24)
    DAY_IN_MINUTES = Decimal(24* 60)
    DAY_IN_SECONDS = Decimal(24* 60 * 60)
    @classmethod
    def gregorian_to_julian(cls, days: 'GregorianBase') -> 'Decimal':
        jDay = cls._Fliegel_VanFlandern(days.year, days.month, days.day)
        jTime = cls._julian_time(days.hour, days.minute, days.second, days.millisecond)
        return Decimal(jDay) + jTime
    @classmethod
    def _Fliegel_VanFlandern(cls, year: 'int', month: 'int', day: 'int') -> 'int':
        """
        this returns proleptic Julian day number, which is the number of days from BC 4714 November 24 12:00(-4713.11.24)
        """
        jDay = 367 * year
        jDay -= int(7 * (year + int((month + 9) / 12)) / 4)
        jDay -= int(3 * (int((year + (month - 9) / 7) / 100) + 1) / 4)
        jDay += int(275 * month / 9)
        jDay += day
        jDay += int(cls.JULIAN_EPOCH)
        return jDay
    @classmethod
    def _julian_time(cls, hour: 'int', minute: 'int', second: 'int', millisecond: 'Decimal') -> 'Decimal':
        jTime: 'Decimal' = Decimal(hour) / cls.DAY_IN_HOURS
        jTime += Decimal(minute) / cls.DAY_IN_MINUTES
        jTime += Decimal(second) / cls.DAY_IN_SECONDS
        jTime += millisecond / (cls.DAY_IN_SECONDS * 1000)
        jTime -= cls._JULIAN_12HOUR_OFFSET
        return jTime
    @classmethod
    def julian_to_gregorian(cls, days: 'Decimal') -> 'GregorianBase':
        date = cls._Fliegel_VanFlandern_Inverse(days.to_integral_value(rounding='ROUND_FLOOR'))
        time = cls._gregorian_time(days - days.to_integral_value(rounding='ROUND_FLOOR'))
        return date.concat_time(time)
    @classmethod
    def _Fliegel_VanFlandern_Inverse(cls, days: 'Decimal') -> 'GregorianBase':
        """
        this accepts proleptic Julian day number, which is the number of days from BC 4714 November 24 12:00(-4713.11.24)
        """
        # adjust Julian day to start at noon, which is the epoch of the Julian calendar. this adjustment make the calculation simple by making the day change at noon instead of midnight.
        adjJD: 'Decimal' = days + cls._JULIAN_12HOUR_OFFSET
        # get the integer part of the adjusted Julian day, which is used for the leap year correction and month calculation. the fractional part is used for time calculation.
        integerPart: 'Decimal' = adjJD.to_integral_value(rounding='ROUND_FLOOR')
        # 400 century block index. for leap year correction
        A: 'Decimal' = ((integerPart - cls._GREGORY_REFORM_JULIAN_OFFSET) / cls.GREGORY_CENTURY_DAYS).to_integral_value(rounding='ROUND_FLOOR')
        # correct leap year correction (+1 day for every 400 years)
        B: 'Decimal' = integerPart + Decimal(1) + A - (A/4).to_integral_value(rounding='ROUND_FLOOR')
        # Epoch offset to BC 4800.3.1: this new epoch make leap year calculation simple
        C: 'Decimal' = B + 1524
        # Year index. for leap year correction
        D: 'Decimal' = ((C - Decimal('122.1')) / cls.JULIAN_YEAR_DAYS).to_integral_value(rounding='ROUND_FLOOR')
        # Day index. for leap year correction
        E: 'Decimal' = (cls.JULIAN_YEAR_DAYS * D).to_integral_value(rounding='ROUND_FLOOR')
        # Month index. 1-based month number, with March as month 1 and February as month 12. for leap year correction
        G: 'Decimal' = ((C - E) / cls._GREGORY_MONTH_RATIO).to_integral_value(rounding='ROUND_FLOOR')
        # (C-E): days of the year, with March 1 as day 1. - (30.6 * G): day of the month, with March 1 as day 1.
        day = C - E - (cls._GREGORY_MONTH_RATIO * G).to_integral_value(rounding='ROUND_FLOOR')
        # change month index to 1-based month number, with January as month 1 and February as month 2
        month = G - 1 if G < 14 else G - 13
        # change year index to actual year number, with year 1 as the first year of the AD era
        year = D - 4716 if month > 2 else D - 4715
        return GregorianBase(
            year=int(year),
            month=int(month),
            day=int(day)
        )
    @classmethod
    def _gregorian_time(cls, fractionalPart: 'Decimal') -> 'GregorianBase':
        if fractionalPart >= 1:
            fractionalPart = fractionalPart - fractionalPart.to_integral_value(rounding='ROUND_FLOOR')
        elif fractionalPart < 0:
            raise ValueError("Fractional part must be non-negative")
        adjFrac = fractionalPart + cls._JULIAN_12HOUR_OFFSET
        hour = (adjFrac * cls.DAY_IN_HOURS).to_integral_value(rounding='ROUND_FLOOR')
        adjFrac -= hour / cls.DAY_IN_HOURS
        minute = (adjFrac * cls.DAY_IN_MINUTES).to_integral_value(rounding='ROUND_FLOOR')
        adjFrac -= minute / cls.DAY_IN_MINUTES
        second = (adjFrac * cls.DAY_IN_SECONDS).to_integral_value(rounding='ROUND_FLOOR')
        adjFrac -= second / cls.DAY_IN_SECONDS
        millisecond = (adjFrac * cls.DAY_IN_SECONDS * 1000)
        return GregorianBase(
            hour=int(hour),
            minute=int(minute),
            second=int(second),
            millisecond=millisecond
        )

class Gregorian:
    __slots__ = (
        '_year', '_month', '_day',
        '_hour', '_minute', '_second', '_millisecond'
    )
    _MONTH_DAYS: 'tuple[int, ...]' = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    _SUPPORTED_NUMERIC_TYPES: 'tuple[type, ...]' = (str, int, float, Decimal)
    @overload
    def __init__(
        self,
        year: 'int' = 1,
        month: 'int' = 1,
        day: 'int' = 1,
        hour: 'int' = 0,
        minute: 'int' = 0,
        second: 'int' = 0,
        millisecond: 'Decimal' = Decimal('0.0'),
    ) -> None: ...
    @overload
    def __init__(
        self,
        dateStr: 'str',
        format: 'str'
    ) -> None: ...
    @overload
    def __init__(
        self,
        julianDay: 'JulianAble'
    ) -> None: ...
    @overload
    def __init__(
        self,
        dayData: 'GregorianBase'
    ) -> None: ...
    @overload
    def __init__(
        self,
        dayData: 'Gregorian'
    ) -> None: ...
    def __init__(self, *args, **kwargs) -> None:
        argsNums = len(args) + len(kwargs)
        if argsNums < 3 and argsNums > 0:
            arg = args[0] if args else None
            # date string with format
            if isinstance(arg, str) or 'dateStr' in kwargs:
                arg = kwargs.get('dateStr', arg)
                if len(args) > 1:
                    ptn = args[1]
                else:
                    ptn = kwargs.get('format', TimeFormat._DEFAULT_DATE_TIME_FORMAT)
                if not isinstance(arg, str) or not isinstance(ptn, str):
                    raise ValueError("Invalid type for 'dateStr' or 'format' argument")
                gData: 'Union[Gregorian, GregorianBase]' = TimeFormat.parse(arg, ptn)
            # julian day
            elif isinstance(arg, (int, float, Decimal, JulianBase)) or 'julianDay' in kwargs:
                arg = kwargs.get('julianDay', arg)
                if not isinstance(arg, (int, float, Decimal, JulianBase)):
                    raise type_exception('julianDay', arg, (int, float, Decimal, JulianBase))
                gData = self._from_julian(arg)
            # gregorian dataclass or gregorian itself
            elif isinstance(arg, (GregorianBase, Gregorian)) or 'dayData' in kwargs:
                arg = kwargs.get('dayData', arg)
                if isinstance(arg, (GregorianBase, Gregorian)):
                    gData = arg
                else:
                    raise type_exception('dayData', arg, (GregorianBase, Gregorian))
            else:
                raise type_exception(self.__class__.__name__, arg, (int, str, Gregorian, GregorianBase, Julian, JulianBase, Decimal, float))
        else:
            gData = GregorianBase(*args, **kwargs)
        self.year, self.month, self.day = gData.year, gData.month, gData.day
        self.hour, self.minute, self.second, self.millisecond = gData.hour, gData.minute, gData.second, gData.millisecond
    
    @property
    def year(self) -> 'int':
        return self._year
    @year.setter
    def year(self, value: 'NumericTypes') -> None:
        if not isinstance(value, self._SUPPORTED_NUMERIC_TYPES):
            raise ValueError("Invalid type for 'year' argument")
        self._year = int(value)
    @property
    def month(self) -> 'int':
        if self._month < 1 or self._month > 12:
            raise ValueError("Month value must be between 1 and 12")
        return self._month
    @month.setter
    def month(self, value: 'NumericTypes') -> None:
        if not isinstance(value, self._SUPPORTED_NUMERIC_TYPES):
            raise ValueError("Invalid type for 'month' argument")
        monthVal = int(value)
        # given month value is 1-based month number, so we need to subtract 1 to make it 0-based month number for calculation. after calculation, we will add 1 to make it 1-based month number again.
        carry, monthVal = divmod(monthVal - 1, 12)
        self.year += carry
        # result divmod(monthVal, 12) is 0-based month. so we need to add 1 to make it 1-based month.
        self._month = monthVal + 1
    @property
    def day(self) -> 'int':
        return self._day
    @day.setter
    def day(self, value: 'NumericTypes') -> None:
        if not isinstance(value, self._SUPPORTED_NUMERIC_TYPES):
            raise ValueError("Invalid type for 'day' argument")
        dayVal = int(value)
        daysMax = self._MONTH_DAYS[self.month - 1] + (1 if self._is_leap_year() and self.month == 2 else 0)
        if dayVal < 1 or dayVal > daysMax:
            jDay = FormatConversion._Fliegel_VanFlandern(self.year, self.month, 1) + dayVal - 1
            # this algorithm is based on the fact that the Julian day starts at noon, so we need to adjust the Julian day by subtracting 0.5 to make it start at midnight.
            gDay = FormatConversion._Fliegel_VanFlandern_Inverse(Decimal(jDay) - FormatConversion._JULIAN_12HOUR_OFFSET)
            self.year, self.month = gDay.year, gDay.month
            self._day = gDay.day
        else:
            self._day = dayVal
    @property
    def hour(self) -> 'int':
        return self._hour
    @hour.setter
    def hour(self, value: 'NumericTypes') -> None:
        if not isinstance(value, self._SUPPORTED_NUMERIC_TYPES):
            raise ValueError("Invalid type for 'hour' argument")
        hourVal = int(value)
        carry, hourVal = divmod(hourVal, 24)
        self.day += carry
        self._hour = hourVal
    @property
    def minute(self) -> 'int':
        return self._minute
    @minute.setter
    def minute(self, value: 'NumericTypes') -> None:
        if not isinstance(value, self._SUPPORTED_NUMERIC_TYPES):
            raise ValueError("Invalid type for 'minute' argument")
        minuteVal = int(value)
        carry, minuteVal = divmod(minuteVal, 60)
        self.hour += carry
        self._minute = minuteVal
    @property
    def second(self) -> 'int':
        return self._second
    @second.setter
    def second(self, value: 'NumericTypes') -> None:
        if not isinstance(value, self._SUPPORTED_NUMERIC_TYPES):
            raise ValueError("Invalid type for 'second' argument")
        secondVal = int(value)
        carry, secondVal = divmod(secondVal, 60)
        self.minute += carry
        self._second = secondVal
    @property
    def millisecond(self) -> 'Decimal':
        return self._millisecond
    @millisecond.setter
    def millisecond(self, value: 'NumericTypes') -> None:
        if not isinstance(value, self._SUPPORTED_NUMERIC_TYPES):
            raise ValueError("Invalid type for 'millisecond' argument")
        msVal = Decimal(str(value))
        carry, msVal = divmod(msVal, 1000)
        self.second += int(carry)
        self._millisecond = msVal
    @property
    def _data(self) -> 'GregorianBase':
        return GregorianBase(
            year=self.year,
            month=self.month,
            day=self.day,
            hour=self.hour,
            minute=self.minute,
            second=self.second,
            millisecond=self.millisecond
        )
    
    @classmethod
    def _from_julian(cls, julian_day: 'JulianAble') -> 'GregorianBase':
        if isinstance(julian_day, int):
            julian_day = Decimal(julian_day)
        elif isinstance(julian_day, float):
            julian_day = Decimal(str(julian_day))
        elif isinstance(julian_day, (JulianBase, Julian)):
            julian_day = julian_day.days
        elif not isinstance(julian_day, Decimal):
            raise ValueError("Invalid type for 'julianDay' argument")
        return FormatConversion.julian_to_gregorian(julian_day)

    def _to_julian(self) -> 'Julian':
        jDay = FormatConversion.gregorian_to_julian(self._data)
        return Julian(jDay)
    def _to_str(self, format: 'str' = TimeFormat._DEFAULT_DATE_TIME_FORMAT) -> 'str':
        timeStr = TimeFormat.strfy(self._data, format)
        return timeStr
    def __str__(self) -> 'str':
        return self._to_str()
    def __add__(self, value: 'Any') -> 'Gregorian':
        if isinstance(value, (GregorianBase, Gregorian)):
            yr = self.year + value.year
            mth = self.month + value.month
            dy = self.day + value.day
            hr = self.hour + value.hour
            min = self.minute + value.minute
            sec = self.second + value.second
            ms = self.millisecond + value.millisecond
        else:
            raise ValueError("Unsupported type for addition with Gregorian")
        return Gregorian(yr, mth, dy, hr, min, sec, ms)
    def __sub__(self, value: 'Any') -> 'Gregorian':
        if isinstance(value, (GregorianBase, Gregorian)):
            yr = self.year - value.year
            mth = self.month - value.month
            dy = self.day - value.day
            hr = self.hour - value.hour
            min = self.minute - value.minute
            sec = self.second - value.second
            ms = self.millisecond - value.millisecond
        else:
            raise ValueError("Unsupported type for subtraction with Gregorian")
        return Gregorian(yr, mth, dy, hr, min, sec, ms)
    @property
    def Julian(self) -> 'Julian':
        return self._to_julian()
    @property
    def day_of_year(self) -> 'int':
        return sum(self._MONTH_DAYS[:self.month - 1]) + self.day + (1 if self._is_leap_year() and self.month > 2 else 0)
    def _is_leap_year(self) -> 'bool':
        if (self.year % 4 == 0 and self.year % 100 != 0) or (self.year % 400 == 0):
            return True
        return False

class Julian:
    @overload
    def __init__(self, julianDay: 'int' = 0) -> None: ...
    @overload
    def __init__(self, julianDay: 'float' = 0.0) -> None: ...
    @overload
    def __init__(self, julianDay: 'str' = '0.0') -> None: ...
    @overload
    def __init__(self, julianDay: 'Decimal' = Decimal('0.0')) -> None: ...
    @overload
    def __init__(self, gregorianDate: 'GregorianBase') -> None: ...
    @overload
    def __init__(self, julianDay: 'Julian') -> None: ...
    @overload
    def __init__(self, julianDay: 'JulianBase') -> None: ...
    def __init__(self, *args, **kwargs) -> None:
        _supportedTypes: 'tuple[type, ...]' = (int, float, str, Decimal, Julian, JulianBase)
        _numericTypes: 'tuple[type, ...]' = _supportedTypes[:-2]
        target = args[0] if args else None
        if isinstance(target, GregorianBase) or 'gregorianDate' in kwargs:
            target = kwargs.get('gregorianDate', target)
            if isinstance(target, GregorianBase):
                days: 'Decimal' = self._from_gregorian(target)
            else:
                raise ValueError("Invalid type for 'gregorianDate' argument")
        elif isinstance(target, _supportedTypes) or 'julianDay' in kwargs:
            target = kwargs.get('julianDay', target)
            if isinstance(target, _numericTypes):
                days = normalize_decimal_type(target, type_exception('julianDay', target, _numericTypes))   # type: ignore
            elif isinstance(target, (JulianBase, Julian)):
                days = target.days
            else:
                raise type_exception('Julian.days', target, _supportedTypes)
        elif len(args) == 0 and len(kwargs) == 0:
            days = Decimal('0.0')
        else:
            raise type_exception(self.__class__.__name__, target, _supportedTypes)
        self.days: 'Decimal' = days
    def _from_number(self, julian_day: Union['int', 'float', 'Decimal']) -> 'Decimal':
        return Decimal(str(julian_day))
    def _from_numeric_str(self, julian_day: 'str') -> 'Decimal':
        return Decimal(julian_day)
    def _from_gregorian(self, gregorian_date: 'GregorianBase') -> 'Decimal':
        return FormatConversion.gregorian_to_julian(gregorian_date)
    
    def __add__(self, value: 'Any') -> 'Julian':
        if isinstance(value, (JulianBase, Julian)):
            return Julian(self.days + value.days)
        elif isinstance(value, (int, float, Decimal)):
            if isinstance(value, float):
                value = Decimal(str(value))
            return Julian(self.days + Decimal(value))
        else:
            raise ValueError("Unsupported type for addition with Julian")
    def __sub__(self, value: 'Any') -> 'Julian':
        if isinstance(value, (JulianBase, Julian)):
            return Julian(self.days - value.days)
        elif isinstance(value, (int, float, Decimal)):
            if isinstance(value, float):
                value = Decimal(str(value))
            return Julian(self.days - Decimal(value))
        else:
            raise ValueError("Unsupported type for subtraction with Julian")
    
    def _to_gregorian(self) -> 'Gregorian':
        gregorianDayTime: 'GregorianBase' = FormatConversion.julian_to_gregorian(self.days)
        return Gregorian(gregorianDayTime)
    @property
    def Gregorian(self) -> 'Gregorian':
        return self._to_gregorian()
    def JulianCentury(self, J2000: 'bool' = True) -> 'Decimal':
        if J2000:
            return (self.days - FormatConversion.J2000_EPOCH) / FormatConversion.JULIAN_CENTURY_DAYS
        return self.days / FormatConversion.JULIAN_CENTURY_DAYS
    def ThousandJulianCentury(self, J2000: 'bool' = True) -> 'Decimal':
        if J2000:
            return (self.days - FormatConversion.J2000_EPOCH) / FormatConversion.JULIAN_THOUSAND_DAYS
        return self.days / FormatConversion.JULIAN_THOUSAND_DAYS
    @property
    def JCY(self) -> 'Decimal':
        return self.JulianCentury(J2000=False)
    @property
    def TJY(self) -> 'Decimal':
        return self.ThousandJulianCentury(J2000=False)
    @property
    def JCY2000(self) -> 'Decimal':
        return self.JulianCentury(J2000=True)
    @property
    def TJY2000(self) -> 'Decimal':
        return self.ThousandJulianCentury(J2000=True)
    @property
    def MJD(self) -> 'Decimal':
        return self.days - FormatConversion.MJD_EPOCH
    @property
    def JD(self) -> 'Decimal':
        return self.days