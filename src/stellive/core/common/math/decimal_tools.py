__doc__ = """this contains `decimal.Decimal` related tools.

# Type annotations:
    - DecimalAbles
        > types that can convert to `Decimal`
        > int, float, str, Decimal contained
# convert funstions:
    - normalize_decimal_type(value: Any, msg: str|Exception)
        > convert given value to `Decimal`
"""
__all__ = ('DecimalAbles', 'normalize_decimal_type')

from typing import (
    Union,
    TypeAlias
)
from decimal import Decimal

DecimalAbles: 'TypeAlias' = Union[int, float, str, Decimal]
"""
types that can convert to Decimal.
contains int, float, str, Decimal
"""

def normalize_decimal_type(value: 'DecimalAbles', msg: 'Union[str, Exception]' = '') -> 'Decimal':
    """
    make Decimal instance from given value
    value should be decimal-convertable.
    int, float, str, Decimal supported.
    str should be numerical. e.g: '1' or '1.0'
    
    Args:
        value (int | float | str | Decimal): value to convert to Decimal
        msg (str | Exception): error messege or exception when given value is not supported
        
    Raises:
        ValueError: raises when given value is not support to convert to Decimal
        msg: raises when msg is not str and given value is not support to convert to Decimal

    Returns:
        Decimal: converted Decimal from value
    """
    # int or str
    if isinstance(value, (int, str)):
        return Decimal(value)
    # float
    elif isinstance(value, float):
        # casting to str for accuracy
        return Decimal(str(value))
    # decimal itself
    elif isinstance(value, Decimal):
        return value
    # not supported type
    else:
        # non-exception error messege
        if isinstance(msg, str):
            raise TypeError(msg if msg else f'invalid type for decimal. expect int, float, str or Decimal but got {type(value)}. given value is: {value}')
        raise msg
