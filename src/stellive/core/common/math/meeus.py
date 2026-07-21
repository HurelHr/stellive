from decimal import (
    Decimal,
    getcontext
)
from dataclasses import dataclass

from stellive.core.common.math.trigonal import cos

class _ContextManager:
    PRECISION_SETTING: 'int' = 4
    def __enter__(self):
        getcontext().prec += self.PRECISION_SETTING
    def __exit__(self, exc_type, exc_val, exc_tb):
        getcontext().prec -= self.PRECISION_SETTING

def _meeus_cos(
    x: 'Decimal',
    A: 'Decimal',
    B: 'Decimal',
    C: 'Decimal'
) -> Decimal:
    with _ContextManager():
        result = A * cos(B + C * x)
    return + result

def _meeus_term(
    x: 'Decimal',
    alpha: 'Decimal',
    A: 'list[Decimal]',
    B: 'list[Decimal]',
    C: 'list[Decimal]'
) -> 'Decimal':
    result: 'Decimal' = Decimal(0)
    with _ContextManager():
        for a, b, c in zip(A, B, C):
            result += _meeus_cos(x, a, b, c)
        term: 'Decimal' = Decimal(1) if x == 0 and alpha == 0 else x ** alpha
        result *= term
    return + result

@dataclass(slots=True)
class MeeusData:
    X: 'Decimal'
    ALPHA: 'Decimal'
    A: 'list[Decimal]'
    B: 'list[Decimal]'
    C: 'list[Decimal]'

def meeus(x: 'list[MeeusData]') -> 'Decimal':
    result: 'Decimal' = Decimal(0)
    for data in x:
        result += _meeus_term(data.X, data.ALPHA, data.A, data.B, data.C)
    return result