from dataclasses import dataclass
from decimal import Decimal

@dataclass
class GregorianBase:
    year: 'int' = 1
    month: 'int' = 1
    day: 'int' = 1
    hour: 'int' = 0
    minute: 'int' = 0
    second: 'int' = 0
    millisecond: 'Decimal' = Decimal('0.0')
    def concat_time(self, other: 'GregorianBase') -> 'GregorianBase':
        hr = other.hour
        min = other.minute
        sec = other.second
        ms = other.millisecond
        return GregorianBase(self.year, self.month, self.day, hr, min, sec, ms)

@dataclass
class JulianBase:
    days: 'Decimal' = Decimal('0.0')