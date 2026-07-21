__doc__ = """this contains Chebyshev formular.
to calculate formular, used Clenshaw algorithm.

# calculation functions:
    - primary_chebyshev(x: Decimal, coeffieicnts: list[Decimal]) -> Decimal:
        > calculate position of body.
        > calculate one axis
    - secondary_chebyshev(x: Decimal, coefficients: list[Decimal]) -> Decimal:
        > calculate velocity of body.
        > calculate one axis
    - chebyshev_normalizer(x: Decimal, xMax: Decimal, xMin: Decimal) -> Decimal:
        > normalize x value to [-1, 1] range.
"""
__all__ = (
    'primary_chebyshev',
    'secondary_chebyshev',
    'chebyshev_normalizer'
)

from decimal import Decimal

# step engine for chebyshev formular by Clenshaw
def _chebyshev_recurrence(
    x: 'Decimal',
    T_1: 'Decimal',
    T_2: 'Decimal',
) -> 'Decimal':
    """
    recurrence formular for Chebyshev formular.
    T_{n+1} = 2xT_{n} - T_{n-1}
    
    Args:
        x (Decimal): x value of T(x)
        T_1 (Decimal): previous term of Chebyshev formular. T_{n}
        T_2 (Decimal): previous term of Chebyshev formular. T_{n-1}
        
    Returns:
        Decimal: next term of Chebyshev formular. T_{n+1}
    """
    
    return 2 * x * T_1 - T_2

def primary_chebyshev(x: 'Decimal', coefficients: 'list[Decimal]') -> 'Decimal':
    """
    calculate position of given coefficients and time
    
    Args:
        x (Decimal): julian time of TDB. [-1, 1]
        coefficients (list[Decimal]): list of coefficients to multiply each term of Chebyshev formular
        
    Returns:
        Decimal: calculated position of given axis
    """
    # initialize Chebyshev formular
    # T₀ = 0, T₁ = x
    t_1: 'Decimal' = x
    t_2: 'Decimal' = Decimal(1)
    term: 'Decimal' = Decimal(0)
    # calculate first two term
    result: 'Decimal' = coefficients[0] * t_2 + coefficients[1] * t_1
    # from n = 2, calcluate remain terms
    for c in coefficients[2:]:
        term = _chebyshev_recurrence(x, t_1, t_2)
        result += c * term
        t_2 = t_1
        t_1 = term
    return result

def secondary_chebyshev(x: 'Decimal', coefficients: 'list[Decimal]') -> 'Decimal':
    """
    calculate velocity of given coefficients and time
    use same coefficient list with position.
    
    Args:
        x (Decimal): julian time of TDB. [-1, 1]
        coefficients (list[Decimal]): list of coefficients to multiply each term of Chebyshev formular
        
    Returns:
        Decimal: calculated velocity of given axis
    """
    # initialize Chebyshev formular
    t_1: 'Decimal' = 2 * x
    t_2: 'Decimal' = Decimal(1)
    term: 'Decimal' = Decimal(0)
    # calculate first two terms
    result: 'Decimal' = coefficients[1] * t_2 + 2 * coefficients[2] * t_1
    # because formular derived, n starts with 3
    for i, c in enumerate(coefficients[3:], start=3):
        term = _chebyshev_recurrence(x, t_1, t_2)
        result += i * c * term
        t_2 = t_1
        t_1 = term
    return result

def chebyshev_normalizer(
    x: 'Decimal',
    xMax: 'Decimal',
    xMin: 'Decimal'
) -> 'Decimal':
    """
    convert x into [-1, 1] range

    Args:
        x (Decimal): x value to convert
        xMax (Decimal): maximum x value in given time range
        xMin (Decimal): minimum x value in given time range

    Returns:
        Decimal: adjusted x value to [-1, 1]
    """
    # use linear minimax normalizer
    return ((2 * (x - xMin)) / (xMax - xMin)) - 1