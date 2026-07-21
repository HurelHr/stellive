__doc__ = """

"""

from typing import (
    Union,
    Self,
    Iterator,
    overload
)
from decimal import Decimal

from stellive.core.common.math.decimal_tools import DecimalAbles, normalize_decimal_type
from stellive.utils.exceptions import (
    type_exception,
    vector_implemented_exception,
    verval_concating
)

def vector_cross(
    i1: 'Decimal',
    j1: 'Decimal',
    k1: 'Decimal',
    i2: 'Decimal',
    j2: 'Decimal',
    k2: 'Decimal'
) -> 'tuple[Decimal, ...]':
    i: 'Decimal' = j1 * k2 - k1 * j2
    j: 'Decimal' = k1 * i2 - i1 * k2
    k: 'Decimal' = i1 * j2 - j1 * i2
    return i, j, k


class VectorBase:
    __slots__ = ('_i', '_j', '_k', '_vi', '_vj', '_vk', '_dimension', '_length', '_unit')
    _axis_names: 'tuple[str, ...]' = ()
    # property
    @property
    def dimension(self) -> 'int':
        if hasattr(self, '_dimension'):
            return getattr(self, '_dimension')
        return self._set_dimension()
    def _set_dimension(self) -> 'int':
        dim: 'int' = 0
        for key in self.__slots__[:3]:
            if hasattr(self, key):
                dim += 1
        setattr(self, '_dimension', dim)
        return dim
    @property
    def length(self) -> 'Decimal':
        if hasattr(self, '_length'):
            return getattr(self, '_length')
        return self._set_length()
    def _set_length(self) -> 'Decimal':
        result: 'Decimal' = Decimal(0)
        for key in self.__slots__[:6]:
            if hasattr(self, key):
                axisVal: 'Decimal' = getattr(self, key)
                result += axisVal * axisVal
        return result.sqrt()
    @property
    def unit(self) -> 'str':
        if hasattr(self, '_unit'): return getattr(self, '_unit')
        else: return ''
    @unit.setter
    def unit(self, value: 'str') -> None:
        self._unit = value
    @property
    def positions(self) -> 'list[Decimal]':
        return [getattr(self, key) for key in self.__slots__[:3] if hasattr(self, key)]
    @property
    def velocities(self) -> 'list[Decimal]':
        return [getattr(self, key) for key in self.__slots__[3:6] if hasattr(self, key)]
    
    # collection
    def __len__(self) -> 'int':
        result: 'int' = 0
        for key in self.__slots__[:6]:
            if hasattr(self, key):
                result += 1
        return result
    def __iter__(self) -> 'Iterator[Decimal]':
        return (getattr(self, key) for key in self.__slots__[:6] if hasattr(self, key))
    def __getitem__(self, key: 'Union[int, str]') -> 'Decimal':
        if isinstance(key, int):
            return self._get_axis_value(key)
        elif isinstance(key, str):
            if key in self._axis_names:
                return self._get_axis_value(self._axis_names.index(key))
            elif key in self.__slots__:
                return self._get_axis_value(key)
            elif f'_{key}' in self.__slots__:
                return self._get_axis_value(f'_{key}')
        raise type_exception(self.__class__.__name__, key, (int, str))
    def items(self) -> 'Iterator[tuple[str, Decimal]]':
        return ((self._get_axis_name(key), getattr(self, key)) for key in self.__slots__[:6] if hasattr(self, key))
    def _get_axis_value(self, name: 'Union[int, str]') -> 'Decimal':
        if isinstance(name, int):
            try:
                name = self.__slots__[name]
            except IndexError as e:
                raise IndexError(f'Vector {self.__class__.__name__} has no index for {name}. this Vector has {verval_concating(self._available_names, concatting='and')} values available.')
        if hasattr(self, name):
            return getattr(self, name)
        elif name in self._axis_names:
            return getattr(self, self._from_axis_name(name))
        raise vector_implemented_exception(self.__class__.__name__, name)
    @classmethod
    def _get_axis_name(cls, internalName: 'str') -> 'str':
        if internalName in cls._axis_names:
            return internalName
        elif internalName in cls.__slots__[:6]:
            indx: 'int' = cls.__slots__.index(internalName)
            return cls._axis_names[indx]
        raise NameError(f'given name: {internalName} is not found on {cls.__name__}. try: {cls.__slots__} or {cls._axis_names}')
    @classmethod
    def _from_axis_name(cls, key: 'str') -> 'str':
        if key in cls._axis_names:
            ind: 'int' = cls._axis_names.index(key)
            return cls.__slots__[ind]
        raise ValueError(f'given key: {key} is not found from {cls.__name__} axis name. avaiaable: {cls._axis_names}')
    @property
    def _available_names(self) -> 'list[str]':
        result: 'list[str]' = []
        for key in self.__slots__:
            if hasattr(self, key): result.append(key)
        if self._axis_names:
            result.extend(self._axis_names)
        return result

    # vector operation
    def __neg__(self) -> 'Self':
        return self.__class__(*[-value for value in self])
    def __add__(self, other: 'Union[Self, list, tuple]') -> 'Self':
        if isinstance(other, (self.__class__, list, tuple)):
            return self.__class__(*[v1 + v2 for v1, v2 in zip(self, other)])
        raise type_exception(f'{type(self)} addition', other, (self.__class__, list, tuple))
    def __sub__(self, other: 'Union[Self, list, tuple]') -> 'Self':
        if isinstance(other, (self.__class__, list, tuple)):
            return self.__class__(*[v1 - v2 for v1, v2 in zip(self, other)])
        raise type_exception(f'{type(self)} substraction', other, (self.__class__, list, tuple))
    @overload
    def __mul__(self, other: 'DecimalAbles') -> 'Self': ...
    @overload
    def __mul__(self, other: 'Self') -> 'Decimal': ...
    def __mul__(self, other: 'Union[Self, int, float, str, Decimal]') -> 'Union[Self, Decimal]':
        if isinstance(other, (int, float, str, Decimal)):
            normMultiplier: 'Decimal' = normalize_decimal_type(other, type_exception(f'{type(self)} scalar product', other, (int, float, str, Decimal)))
            return self.__class__(*[c1 * normMultiplier for c1 in self])
        elif self.__class__ == type(other):
            return self.dot(other)
        raise type_exception(f'{type(self)} multiply', other, (self.__class__, float, str))
    def __truediv__(self, other: 'DecimalAbles') -> 'Self':
        if isinstance(other, (int, float, str, Decimal)):
            normDivider: 'Decimal' = normalize_decimal_type(other, type_exception(f'{type(self)} scalar divide', other, (int, float, str, Decimal)))
            return self.__class__(*[value / normDivider for value in self])
        raise type_exception(f'{type(self)} scalar divide', other, (self.__class__, float, str))
    def __matmul__(self, other: 'Self') -> 'Self':
        if self.__class__ == type(other):
            return self.cross(other)
        raise type_exception(f'{type(self)} cross product', other, self.__class__)
    def cross(self, other: 'Self') -> 'Self':
        """cross product"""
        if self.__class__ != type(other):
            raise ValueError('vector cross operation only supports same type.')
        if self.dimension == 3 and other.dimension == 3:
            return self.__class__(*vector_cross(*self.positions, *other.positions))
        raise NotImplementedError(f'vector cross product only support 3-dimension vector. this only has {self.dimension}-Dimension')
    def dot(self, other: 'Self') -> 'Decimal':
        if self.__class__ != type(other):
            raise ValueError('vector dot operation only supports same type.')
        product: 'Decimal' = Decimal()
        for c1, c2 in zip(self, other):
            product += c1 * c2
        return product