from typing import overload
from decimal import Decimal

from stellive.core.common.math.decimal_tools import (
    DecimalAbles,
    normalize_decimal_type
)
from stellive.utils.exceptions import (
    type_exception,
    vector_implemented_exception
)

class Elliptic:
    __slots__: 'tuple[str, ...]' = ('_a', '_b', '_e', '_m', '_i', '_asc', '_perh', '_L', '_k', '_h', '_q', '_p', '_f')
    _modified_axis: 'tuple[str, ...]' = ('_a', '_L', '_k', '_h', '_q', '_p')
    _Keplerian_axis: 'tuple[str, ...]' = ('_a', '_e', '_m', '_i', '_asc', '_perh')
    @overload
    def __init__(
        self,
        *,
        majorAxis: 'DecimalAbles',
        meanLongitude: 'DecimalAbles',
        k: 'DecimalAbles',
        h: 'DecimalAbles',
        q: 'DecimalAbles',
        p: 'DecimalAbles'
    ) -> None: ...
    @overload
    def __init__(
        self,
        *,
        majorAxis: 'DecimalAbles',
        eccentricity: 'DecimalAbles',
        meanAnomaly: 'DecimalAbles',
        inclination: 'DecimalAbles',
        ascendingNode: 'DecimalAbles',
        perihelion: 'DecimalAbles'
    ) -> None: ...
    def __init__(self, **kwargs) -> None:
        kwargs = {key: normalize_decimal_type(value, type_exception(self.__class__.__name__, value, DecimalAbles)) for key, value in kwargs.items()}
        # Keplerian element
        if 'eccentricity' in kwargs:
            self._from_keplerian(**kwargs)
        # modified element
        else:
            self._from_modified(**kwargs)
    def _from_modified(
        self,
        *,
        majorAxis: 'Decimal',
        meanLongitude: 'Decimal',
        k: 'Decimal',
        h: 'Decimal',
        q: 'Decimal',
        p: 'Decimal'
    ) -> None:
        self._a = majorAxis
        self._L = meanLongitude
        self._k = k
        self._h = h
        self._q = q
        self._p = p
    def _from_keplerian(
        self,
        *,
        majorAxis: 'Decimal',
        eccentricity: 'Decimal',
        meanAnomaly: 'Decimal',
        inclination: 'Decimal',
        ascendingNode: 'Decimal',
        perihelion: 'Decimal'
    ) -> None:
        self._a = majorAxis
        self._e = eccentricity
        self._m = meanAnomaly
        self._i = inclination
        self._asc = ascendingNode
        self._perh = perihelion
        
    @property
    def longAxis(self) -> 'Decimal':
        if hasattr(self, '_a'):
            return self._a
        raise vector_implemented_exception(self.__class__.__name__, 'longAxis')
    @property
    def shortAxis(self) -> 'Decimal':
        if hasattr(self, '_b'):
            return self._b
        raise vector_implemented_exception(self.__class__.__name__, 'shortAxis')
    @property
    def eccentricity(self) -> 'Decimal':
        if hasattr(self, '_e'):
            return self._e
        raise vector_implemented_exception(self.__class__.__name__, 'eccentricity')
    @property
    def focus(self) -> 'Decimal':
        if hasattr(self, '_f'):
            return self._f
        raise vector_implemented_exception(self.__class__.__name__, 'focus')
    @property
    def a(self) -> 'Decimal':
        if hasattr(self, '_a'):
            return self._a
        raise vector_implemented_exception(self.__class__.__name__, 'a')
    @property
    def b(self) -> 'Decimal':
        if hasattr(self, '_b'):
            return self._b
        raise vector_implemented_exception(self.__class__.__name__, 'b')
    @property
    def e(self) -> 'Decimal':
        if hasattr(self, '_e'):
            return self._e
        raise vector_implemented_exception(self.__class__.__name__, 'e')
    @property
    def f(self) -> 'Decimal':
        if hasattr(self, '_f'):
            return self._f
        raise vector_implemented_exception(self.__class__.__name__, 'f')
    @property
    def k(self) -> 'Decimal':
        if hasattr(self, '_k'):
            return self._k
        raise vector_implemented_exception(self.__class__.__name__, 'k')
    @property
    def h(self) -> 'Decimal':
        if hasattr(self, '_h'):
            return self._h
        raise vector_implemented_exception(self.__class__.__name__, 'h')
    @property
    def q(self) -> 'Decimal':
        if hasattr(self, '_q'):
            return self._q
        raise vector_implemented_exception(self.__class__.__name__, 'q')
    @property
    def p(self) -> 'Decimal':
        if hasattr(self, '_p'):
            return self._p
        raise vector_implemented_exception(self.__class__.__name__, 'p')