from decimal import Decimal

from stellive.core.common.math.decimal_tools import (
    DecimalAbles,
    normalize_decimal_type
)
from stellive.utils.exceptions import type_exception

from stellive.core.space.frame.geometry.base import VectorBase


class Spherical(VectorBase):
    _axis_names = ('longitude', 'latitude', 'radius')
    def __init__(
        self,
        longitude: 'DecimalAbles',
        latitude: 'DecimalAbles',
        radius: 'DecimalAbles'
    ) -> None:
        for key, value in zip(self.__slots__, (longitude, latitude, radius)):
            setattr(self, key, normalize_decimal_type(value, type_exception(key, value, DecimalAbles)))     # type: ignore
    @property
    def longitude(self) -> 'Decimal': return self._get_axis_value(0)
    @property
    def latitude(self) -> 'Decimal': return self._get_axis_value(1)
    @property
    def radius(self) -> 'Decimal': return self._get_axis_value(2)
    @property
    def L(self) -> 'Decimal': return self.longitude
    @property
    def B(self) -> 'Decimal': return self.latitude
    @property
    def R(self) -> 'Decimal': return self.radius
    @property
    def theta(self) -> 'Decimal': return self.latitude
    @property
    def phi(self) -> 'Decimal': return self.longitude