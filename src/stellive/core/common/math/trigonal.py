__doc__ = """this contains trigonal functions using Decimal

# constants:
    - PI: Decimal
        > π value in 34 precision
        > calculate pi value using Machin's algorithm
    - HALF_PI: Decimal
        > π/2 value in 34 presicion
    - TWO_PI: Decimal
        > 2π value in 34 presicion

# trigonal functions:
    - sin(x: Decimal) -> Decimal
        > calculate sine value using Taylor's series
    - cos(x: Decimal) -> Decimal
        > calculate cosine value using Taylor's series
    - tan(x: Decimal) -> Decimal
        > calculate tangent value using sin/cos
    
    - asin(x: Decimal) -> Decimal
        > arcsine or sin⁻¹
    - acos(x: Decimal) -> Decimal
        > arccosine or cos⁻¹
    - atan(x: Decimal) -> Decimal
        > arctan or tan⁻¹
        > calculate arctangent
    - atan2(y: Decimal, x: Decimal) -> Decimal
        > arctan or tan⁻¹
        > calculate arctangent
        > avoid div 0 error.
        > if x == 0, return ±π/2 depends on sign of y.

# conversion functions:
    - degree(deg: Decimal, min: Decimal, sec: Decimal) -> Decimal
        > compose all degree segment to degree
        > returns degree
    - to_radian(deg: Decimal) -> Decimal
        > convert degree to radian value
    - to_degree(rad: Decimal) -> Decimal
        > convert radian to degree
        
# precission
- this module using `_ContextManager` to address precise calculation.
    in `decimal` module, `getcontext` can control precision of `Decimal` via `getcontext().prec` attribute.
    `_ContextManager` add specific value to `getcontext().prec` while calculation.
    when calculation is done, `_ContextManager` restore precision to normal.
    to use `with` annotation with `ContextManager` can control precise calculation.
"""
__all__ = (
    'PI', 'HALF_PI', 'TWO_PI',
    'degree', 'to_radian', 'to_degree',
    'sin', 'cos', 'tan', 'asin', 'atan', 'atan2'
)

from typing import Optional
from decimal import (
    Decimal,
    getcontext
)

# precision control
class _ContextManager:
    # gurad numbers
    PRECISION_SETTING: 'int' = 5
    # with annotation
    def __enter__(self):
        getcontext().prec += self.PRECISION_SETTING
    def __exit__(self, exc_type, exc_val, exc_tb):
        getcontext().prec -= self.PRECISION_SETTING

# pure taylor series calculation for arctangent
def _atan(x: 'Decimal') -> 'Decimal':
    """
    calculate arctangent value.
    x have to [-1, 1] range. if not, it'll be trapped infinite loop.
    
    Args:
        x (Decimal): radian value [-1, 1]
    
    Returns:
        Decimal: arctangent value
    """
    # calculate taylor's series
    with _ContextManager():
        term: 'Decimal' = x
        x2: 'Decimal' = x * x
        termN: 'Decimal' = Decimal(1)
        sign: 'Decimal' = Decimal(1)
        result: 'Decimal' = Decimal(0)
        while result != result + term:
            result += term
            
            # next term
            x *= x2
            sign *= Decimal(-1)
            termN += Decimal(2)
            term = sign * x / termN
    # restore precision
    return + result

# π calculator
def _pi() -> 'Decimal':
    """
    calculate π value using Machin's formular
    
    Returns:
        Decimal: π value
    """
    with _ContextManager():
        # Machin's term
        x1: 'Decimal' = Decimal(1) / Decimal(5)
        x2: 'Decimal' = Decimal(1) / Decimal(239)
        # Machin's formular
        result: 'Decimal' = 16 * _atan(x1) - 4 * _atan(x2)
    # restore precision
    return + result
# π/2 calculator
def _half_pi(pi: 'Optional[Decimal]') -> 'Decimal':
    """
    calculate π/2 value

    Args:
        pi (Decimal | None): pre-calculated π value to save compute resource.
            if None: re-calculate π value using `_pi` function.

    Returns:
        Decimal: π/2 value
    """
    return (pi if pi else _pi()) / 2
# 2π calculator
def _two_pi(pi: 'Optional[Decimal]') -> 'Decimal':
    """
    calculate 2π value

    Args:
        pi (Decimal | None): pre-calculated π value to save compute resource.
            if None: re-calculate π value using `_pi` function.

    Returns:
        Decimal: 2π value
    """
    return (pi if pi else _pi()) * 2

# set constant
with _ContextManager():
    PI = _pi()
    """regular pi value"""
    HALF_PI = _half_pi(PI)
    """half of pi value"""
    TWO_PI = _two_pi(PI)
    """two times of pi value for trigonal function normalize"""

# converters
# (degree, minute, seconds) to degree
def degree(deg: 'Decimal', min: 'Decimal', sec: 'Decimal') -> Decimal:
    """
    merge degree, minute, second to degree value.
    
    Args:
        deg (Decimal): degree value (deg°)
        min (Decimal): minute value (min')
        sec (Decimal): second value (sec")

    Returns:
        Decimal: degree value (°)
    """
    # merge to degree
    with _ContextManager():
        result: 'Decimal' = deg + min / 60 + sec / 3600
    # restore precision
    return + result
# radian converter
def to_radian(deg: 'Decimal') -> 'Decimal':
    """
    convert degree to radian
    
    Args:
        deg (Decimal): degree value (deg°)
        
    Returns:
        Decimal: radian value (rad)
    """
    with _ContextManager():
        result: 'Decimal' =  deg * (PI / Decimal(180))
    # restore precision
    return + result
def sec_to_radian(arcSec: 'Decimal') -> 'Decimal':
    """
    convert arc second to radian
    
    Args:
        arcSec (Decimal): arc second value (second")
        
    Returns:
        Decimal: radian value (rad)
    """
    with _ContextManager():
        # 180° * 60 * 60 = 648,000"
        result: 'Decimal' =  arcSec * (PI / Decimal(648000))
    # restore precision
    return + result
# degree converter
def to_degree(rad: 'Decimal') -> 'Decimal':
    """
    convert radian to dgree
    
    Args:
        rad (Decimal): radian value
        
    Returns:
        Decimal: dgree value (deg°)
    """
    with _ContextManager():
        result: 'Decimal' = rad * (Decimal(180) / PI)
    # restore precision
    return + result
# radian normalizer
def _trig_radian(rad: 'Decimal') -> 'Decimal':
    """
    this function maintain radian value [-2π, 2π]

    Args:
        rad (Decimal): radian value to modulo

    Returns:
        Decimal: radian value in [-2π, 2π]
    """
    with _ContextManager():
        result: 'Decimal' =  rad % TWO_PI
    # restore precision
    return + result

def sin(x: 'Decimal') -> 'Decimal':
    """
    calculate sine value
    
    Args:
        x (Decimal): radian value
        
    Returns:
        Decimal: sine value
    """
    
    with _ContextManager():
        # normalize radian value
        x = _trig_radian(x)
        # initialize Taylor's series
        term: 'Decimal' = x
        x2: 'Decimal' = x * x
        result: 'Decimal' = Decimal()
        divCoefficient: 'Decimal' = Decimal(1)
        sign: 'Decimal' = Decimal(1)
        termN: 'Decimal' = Decimal(1)
        # calculate Taylor's series
        while result != result + term:
            result += term
            
            # next term
            x *= x2
            divCoefficient = divCoefficient * (termN + 1) * (termN + 2)
            sign *= Decimal(-1)
            termN += Decimal(2)
            term = sign * x / divCoefficient
    # restore precision
    return + result
def cos(x: 'Decimal') -> 'Decimal':
    """
    calculate cosine value
    
    Args:
        x (Decimal): radian value
        
    Returns:
        Decimal: cosine value
    """
    with _ContextManager():
        # normalize radian value
        x = _trig_radian(x)
        # initialize Taylor's series
        term: 'Decimal' = Decimal(1)
        x2: 'Decimal' = x * x
        x = Decimal(1)
        result: 'Decimal' = Decimal()
        divCoefficient: 'Decimal' = Decimal(1)
        sign: 'Decimal' = Decimal(1)
        termN: 'Decimal' = Decimal(0)
        # calculate Taylor's series
        while result != result + term:
            result += term
            
            # next term
            x *= x2
            divCoefficient = divCoefficient * (termN + 1) * (termN + 2)
            sign *= Decimal(-1)
            termN += Decimal(2)
            term = sign * x / divCoefficient
    # restore precision
    return + result
def tan(x: 'Decimal') -> 'Decimal':
    """
    calculate tangent value
    
    Args:
        x (Decimal): radian value
        
    Returns:
        Decimal: tangent value
    """
    # get a sine and cosine value
    cosVal: 'Decimal' = cos(x)
    sinVal: 'Decimal' = sin(x)
    # check zero division error
    if cosVal == Decimal(0):
        raise ZeroDivisionError(f'given angle {x} is not defined on tangent.')
    with _ContextManager():
        # calculate sin/cos
        result: 'Decimal' = sinVal / cosVal
    # restore precision
    return + result
def asin(x: 'Decimal') -> 'Decimal':
    """
    calculate arcsine value
    calculate sin⁻¹(x)
    
    Args:
        x (Decimal): radian value [-1, 1]
        
    Returns:
        Decimal: arcsine value
    """
    # when 1
    if x == Decimal(1): return HALF_PI
    # when -1
    elif x == Decimal(-1): return -HALF_PI
    # when out of range
    elif x > Decimal(1) or x < Decimal(-1): raise ValueError(f'given value {x} is out of range. value must be in [-1, 1]')
    # when -1 < x < 1
    with _ContextManager():
        slope: 'Decimal' = (Decimal(1) - x * x).sqrt()
        slope = x / slope
    return atan(slope)
def acos(x: 'Decimal') -> 'Decimal':
    """
    calculate arccosine value
    calculate cos⁻¹(x)
    
    Args:
        x (Decimal): radian value [-1, 1]
        
    Returns:
        Decimal: arccosine value
    """
    # when 0
    if x == Decimal(0): return HALF_PI
    # when out of range
    elif x > Decimal(1) or x < Decimal(-1): raise ValueError(f'given value {x} is out of range. value must be in [-1, 1]')
    # when -1 < x < 1
    with _ContextManager():
        slope: 'Decimal' = (Decimal(1) - x * x).sqrt()
        slope = slope / x
    return atan(slope)
def atan(x: 'Decimal') -> 'Decimal':
    """
    calculate arctangent value
    calculate tan⁻¹(x)
    
    Args:
        x (Decimal): radian value
        
    Returns:
        Decimal: arctangent value
    """
    # when x < -1
    if x < Decimal(-1):
        with _ContextManager():
            x = Decimal(1) / x
        return -HALF_PI - _atan(x)
    # when x > 1
    elif x > Decimal(1):
        with _ContextManager():
            x = Decimal(1) / x
        return HALF_PI - _atan(x)
    # when -1 < x < 1
    else:
        return _atan(x)
def atan2(y: 'Decimal', x: 'Decimal') -> 'Decimal':
    """
    calculate arctangent value
    calculate tan⁻¹(y/x)
    
    Args:
        y (Decimal): radian value
        x (Decimal): radian value
        
    Returns:
        Decimal: arctangent value
    """
    if x == 0:
        if y > 0:
            return HALF_PI
        elif y < 0:
            return -HALF_PI
        else:
            return Decimal(0)
    else:
        with _ContextManager():
            slope = y / x
        if x > 0:
            return atan(slope)
        else:
            if y >= 0:
                return atan(slope) + PI
            else:
                return atan(slope) - PI
