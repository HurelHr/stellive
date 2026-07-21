from typing import (
    Union,
    TYPE_CHECKING
)
from enum import (
    Enum,
    auto
)
import re
from decimal import Decimal

from stellive.core.time.format.base import GregorianBase

if TYPE_CHECKING:
    from stellive.core.time.format.formats import Gregorian

class TimeFormat:
    class SeparatorType(Enum):
        TIME = auto()
        DATE = auto()
    _DEFAULT_DATE_FORMAT = 'YYYY.MM.DD'
    _DEFAULT_TIME_FORMAT = 'hh:mm:ss'
    _DEFAULT_DATE_TIME_FORMAT = _DEFAULT_DATE_FORMAT + ' ' + _DEFAULT_TIME_FORMAT
    _IERS_NASA_DATE_TIME_FORMAT = 'YYYY M D h m ss.ssssss'
    """This format is used by IERS and NASA JPL. they use this format on observation data."""
    _FITS_DATE_TIME_FORMAT = 'YYYY-MM-DDThh:mm:ss.ssssss'
    """This format is used by the Flexible Image Transport System (FITS) standard, which is commonly used in astronomy for storing and transmitting data. Hubble Space Telescope and James Webb Space Telescope use this format"""
    _DAY_OF_YEAR_FORMAT = 'YYYY-DDDThh:mm:ss'
    """This format is used by NASA to transmit data via DSN(Deep Space Network) or used for satellite orbit tracking system. This format make date calculation fast. DDD represents the day of the year, 1 to 365(366 for leap year)"""
    _ISO_8601_DATE_TIME_FORMAT = 'YYYY-MM-DDThh:mm:ssZ'
    """This format is used by various systems such as Web APIs, Database, Programming languages, and many more. this format is written by UTC time format. Z repersent its timezone."""
    _ISO_8601_DATE_TIME_FORMAT_TIMEZONE_OFFSET = 'YYYY-MM-DDThh:mm:ss±hh:mm'
    """This format is used by various systems such as Web APIs, Database, Programming languages, and many more. this format is written by UTC time format. hhmm repersent its timezone(time difference to Greenwitch Obsorvatory time)."""
    _RFC2822_DATE_TIME_FORMAT = 'Day, DD MMM YYYY hh:mm:ss ±hhmm'
    """This format is used by HTTP protocol, email, and many other internet protocols. Day repersent the day of the week(sun, mon, tue, wed, thu, fri, sat). MMM repersent the month name. ±hhmm repersent its timezone(time difference to Greenwitch Obsorvatory time)."""
    _ASTRONOMICAL_DATE_FORMAT = '±YYYY-MM-DD'
    """AD 1 is year 1, BC 1 is year 0, BC 2 is year -1. for AD years, year number is written same as it is. for BC years, year number is written as -(YYYY-1) value."""

    _NUMBER_PATTERN = re.compile(r'([\d]{1,4})')
    _NUMBER_WITH_SEPARATOR_PATTERN = re.compile(r'([\d]{1,4})([^\d])')
    _MONTH_NAMES = (
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    )
    _MONTH_ABBREVIATIONS = tuple(name[:3] for name in _MONTH_NAMES)
    _MONTH_PATTERN = re.compile(rf'({'|'.join(_MONTH_NAMES + _MONTH_ABBREVIATIONS)})', re.IGNORECASE)
    
    _YEARS = ('YYYY', 'YY', 'Y', '%Y', 'yyyy', 'yy', 'y', '%y')
    _MONTHS = ('MMM', 'MM', 'M', '%M', 'mmm')
    _DAYS = ('DD', 'D', '%D', 'dd', 'd', '%d')
    _HOURS = ('HH', 'H', '%H', 'hh', 'h', '%h')
    _MINUTES = ('mm', 'm', '%m')
    _SECONDS = ('ss', 's', '%S')
    _MILLISECONDS = ('SSS', 'SS', 'S', '%f')
    _NOON_INDICATORS = ('A', 'a', '%p')
    _TIMEZONE_INDICATORS = ('Z', '%z')
    _ASTRO_INDICATORS = re.compile(r'@[\w]')

    _FORMAT_PATTERN = re.compile(rf'({'|'.join(_YEARS + _MONTHS + _DAYS + _HOURS + _MINUTES + _SECONDS + _MILLISECONDS + _NOON_INDICATORS + _TIMEZONE_INDICATORS)})')
    _FORMAT_WITH_SEPARATORS_PATTERN = re.compile(rf'({_FORMAT_PATTERN.pattern})([^\w])')

    @classmethod
    def parse(cls,
        date_str: 'str',
        format: 'str' = _DEFAULT_DATE_TIME_FORMAT
    ) -> 'GregorianBase':
        input_segment = re.findall(cls._NUMBER_PATTERN, date_str)
        format_segment = re.findall(cls._FORMAT_PATTERN, format)
        # segment type normalize
        input_segment = [str(seg) for seg in input_segment]
        
        full_segment: 'dict[str, str]'= {}
        if len(input_segment) > len(format_segment):
            raise ValueError("Input string has more segments than format string")
        if len(input_segment) == 6 or len(input_segment) == 7:
            full_segment = dict(zip([cls._format(f) for f in format_segment], input_segment))
        else:
            format_types = [cls._format(f) for f in format_segment]
            # month name
            month_segment = re.search(cls._MONTH_PATTERN, date_str)
            if month_segment:
                full_segment['month'] = cls._parse_month_name(month_segment.group(1)).__str__()
                format_types.remove('month')
            # other numeric segments
            full_segment.update(zip(format_types, input_segment))
        # normalize segment data type
        numerizedDict: 'dict[str, int]' = {}
        decimalDict: 'dict[str, Decimal]' = {}
        for key, value in full_segment.items():
            if value.isdigit():
                if key == 'millisecond':
                    decimalDict[key] = Decimal(value)
                else:
                    numerizedDict[key] = int(value)
            else:
                raise ValueError(f"Invalid format string: given {format}")

        result = GregorianBase(
            numerizedDict.get('year', 1), numerizedDict.get('month', 1), numerizedDict.get('day', 1),
            numerizedDict.get('hour', 0), numerizedDict.get('minute', 0), numerizedDict.get('second', 0),
            decimalDict.get('millisecond', Decimal())
        )
        return result
    @classmethod
    def _format(cls, format: 'str') -> 'str':
        format_type = {
            'year': cls._YEARS,
            'month': cls._MONTHS,
            'day': cls._DAYS,
            'hour': cls._HOURS,
            'minute': cls._MINUTES,
            'second': cls._SECONDS,
            'millisecond': cls._MILLISECONDS,
        }
        for k, v in format_type.items():
            if format in v:
                return k
        raise ValueError("Unsupported format string")
    @classmethod
    def _separator_type(cls, format: 'str') -> 'SeparatorType':
        if ':' in format or 'T' in format:
            return cls.SeparatorType.TIME
        return cls.SeparatorType.DATE
    @classmethod
    def _parse_month_name(cls, month_str: 'str') -> 'int':
        month_str = month_str.lower()
        for i, name in enumerate(cls._MONTH_NAMES):
            if month_str == name.lower():
                return i + 1
        for i, abbr in enumerate(cls._MONTH_ABBREVIATIONS):
            if month_str == abbr.lower():
                return i + 1
        raise ValueError("Invalid month name")
    @classmethod
    def strfy(cls, data: Union['GregorianBase', 'Gregorian'], format: 'str' = _DEFAULT_DATE_TIME_FORMAT) -> 'str':
        for pthGroup, value in zip(
            (cls._YEARS, cls._MONTHS, cls._DAYS, cls._HOURS, cls._MINUTES, cls._SECONDS, cls._MILLISECONDS),
            (data.year, data.month, data.day, data.hour, data.minute, data.second, data.millisecond)
        ):
            for ptn in pthGroup:
                if ptn in format:
                    format = format.replace(ptn, f"{value:0{len(ptn)}d}")
                    break
        
        return format