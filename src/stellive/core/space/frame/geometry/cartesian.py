from typing import overload
from decimal import Decimal

from stellive.core.common.math.decimal_tools import (
    DecimalAbles,
    normalize_decimal_type
)
from stellive.utils.exceptions import type_exception
from stellive.core.space.frame.geometry.base import VectorBase

class Cartesian(VectorBase):
    _axis_names: 'tuple[str, ...]' = ('x', 'y', 'z', 'vx', 'vy', 'vz')
    @overload
    def __init__(
        self,
        x: 'DecimalAbles',
        y: 'DecimalAbles',
        z: 'DecimalAbles',
        *,
        vx: 'DecimalAbles',
        vy: 'DecimalAbles',
        vz: 'DecimalAbles'
    ) -> None: ...
    @overload
    def __init__(
        self,
        x: 'DecimalAbles',
        y: 'DecimalAbles',
        *,
        vx: 'DecimalAbles',
        vy: 'DecimalAbles'
    ) -> None: ...
    @overload
    def __init__(
        self,
        x: 'DecimalAbles',
        *,
        vx: 'DecimalAbles'
    ) -> None: ...
    @overload
    def __init__(
        self,
        x: 'DecimalAbles',
        y: 'DecimalAbles',
        z: 'DecimalAbles',
    ) -> None: ...
    @overload
    def __init__(
        self,
        x: 'DecimalAbles',
        y: 'DecimalAbles',
    ) -> None: ...
    @overload
    def __init__(
        self,
        x: 'DecimalAbles',
    ) -> None: ...
    def __init__(self, *args, **kwargs) -> None:
        _cur: 'int' = 0
        for k in self.__slots__[:3]:
            if k in kwargs:
                continue
            else:
                if _cur < len(args):
                    kwargs[k] = args[_cur]
                    _cur += 1
                else:
                    break
        for k, v in kwargs.items():
            if k in self._axis_names:
                k = self._from_axis_name(k)
            else:
                k = k if k.startswith('_') else '_' + k
            if k not in self.__slots__:
                raise NameError(f'invalid attribute error. given name {k} is not valid. try: {self.__slots__} or {self._axis_names}')
            v = normalize_decimal_type(v, type_exception('Cartesian', v, DecimalAbles))
            setattr(self, k, v)
    @property
    def x(self) -> 'Decimal':
        return self._get_axis_value(0)
    @property
    def y(self) -> 'Decimal':
        return self._get_axis_value(1)
    @property
    def z(self) -> 'Decimal':
        return self._get_axis_value(2)
    @property
    def vx(self) -> 'Decimal':
        return self._get_axis_value(3)
    @property
    def vy(self) -> 'Decimal':
        return self._get_axis_value(4)
    @property
    def vz(self) -> 'Decimal':
        return self._get_axis_value(5)
