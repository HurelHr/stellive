from typing import (
    Any,
    Union
)
from decimal import Decimal

from stellive.utils.exceptions import type_exception
from stellive.core.common.math.decimal_tools import (
    DecimalAbles,
    normalize_decimal_type
)
from stellive.core.source.times.nasa.delta_T import deltaTs

class _DataPoint:
    __slots__ = ('_year', '_deltaT', 'child')
    def __init__(
        self,
        year: 'DecimalAbles',
        delta_t: 'DecimalAbles'
    ) -> None:
        self.year = year            # type: ignore
        self.deltaT = delta_t       # type: ignore
        self.child: 'Union[None, _DataPoint]' = None
    @property
    def year(self) -> 'Decimal':
        return self._year
    @year.setter
    def year(self, value: 'Any') -> None:
        self._year = normalize_decimal_type(value, type_exception('year', value, DecimalAbles))
    @property
    def deltaT(self) -> 'Decimal':
        return self._deltaT
    @deltaT.setter
    def deltaT(self, value: 'Any') -> None:
        self._deltaT = normalize_decimal_type(value, type_exception('deltaT', value, DecimalAbles))

class NASA_Delta_T_Model:
    data: 'list[_DataPoint]' = []
    @classmethod
    def _load_model_data(cls) -> None:
        parent: 'Union[None, _DataPoint]' = None
        for row in deltaTs:
            # column 0: year, column 1: delta T
            data_point = _DataPoint(row[0], row[1])
            cls.data.append(data_point)
            # link each data point to the next one for easier searching
            if parent is not None:
                parent.child = data_point
            parent = data_point
    @classmethod
    def get_delta_t(cls, year: 'Union[str, int, float, Decimal]') -> 'Decimal':
        """
        calculate Delta T(TT - UTC) using NASA's data model.
        this returns the value of Delta T in seconds for a given year.
        """
        if not isinstance(year, (str, int, float, Decimal)):
            raise TypeError("Year must be a string, integer, float, or Decimal.")
        # normalize year to Decimal for precision
        if isinstance(year, Decimal):
            year = year
        elif isinstance(year, float):
            year = Decimal(str(year))
        else:
            year = Decimal(year)
        # load model data if not already loaded
        if not cls.data:
            cls._load_model_data()
        # search for the correct data point based on the year
        for data_point in cls.data:
            # if the year is between the current data point and the next one, return the current data point's delta T
            if data_point.child is not None:
                if data_point.year <= year < data_point.child.year:
                    diff = data_point.child.deltaT - data_point.deltaT
                    yr_diff = data_point.child.year - data_point.year
                    stiffness = diff / yr_diff
                    return data_point.deltaT + (year - data_point.year) * stiffness
        # if the year is outside the range of the data points, use the polynomial model for extrapolation
        t = (year - 1820) / 100
        return -20 + 32 * t ** 2

# Polynomial model of TT-UTC(delta T) from NASA
class NASA_Polynomial_Model:
    dataTerms: 'dict[str, list[str]]' = {
            '-500to500': ['10583.6', '-1014.41', '33.78311', '-5.952053', '-0.1798452', '0.022174192', '0.0090316521'],
            '500to1600': ['1574.2', '-556.01', '71.23472', '0.319781', '-0.8503463', '-0.005050998', '0.0083572073'],
            '1600to1700': ['120', '-0.9808', '-0.01532', '1/7129'],
            '1700to1800': ['8.83', '0.1603', '-0.0059285', '0.00013336', '-1/1174000'],
            '1800to1860': ['13.72', '-0.332447', '0.0068612', '0.0041116', '-0.00037436', '0.0000121272', '-0.0000001699', '0.000000000875'],
            '1860to1900': ['7.62', '0.5737', '-0.251754', '0.01680668', '-0.0004473624', '1/233174'],
            '1900to1920': ['-2.79', '1.494119', '-0.0598939', '0.0061966', '-0.000197'],
            '1920to1941': ['21.20', '0.84493', '-0.076100', '0.0020936'],
            '1941to1961': ['29.07', '0.407', '-1/233', '1/2547'],
            '1961to1986': ['45.45', '1.067', '-1/260', '-1/718'],
            '1986to2005': ['63.86', '0.3345', '-0.060374', '0.0017275', '0.000651814', '0.00002373599'],
            '2005to2050': ['62.92', '0.32217', '0.005589']
    }
    """data terms {year_range: [term0, term2, term3, ...]}"""
    @classmethod
    def get_delta_t(
        cls,
        year: 'Union[str, int, float, Decimal]',
        month: 'Union[str, int, float, Decimal]'
    ) -> 'Decimal':
        """
        Calculate Delta T(TT - UTC) using NASA's polynomial model.
        this returns the value of Delta T in seconds for a given year and month.
        """
        # normalize inputs to Decimal for precision
        year = Decimal(str(year))
        month = Decimal(str(month))
        # center of the given month
        y = year + (month - Decimal('0.5')) / 12
        # polynomial branches based on year ranges
        if -500 <= year < 500:
            u = y / 100
            return cls._calculate_polynomial(cls.dataTerms['-500to500'], u)
        elif 500 <= year < 1600:
            u = (y - 1000) / 100
            return cls._calculate_polynomial(cls.dataTerms['500to1600'], u)
        elif 1600 <= year < 1700:
            t = y - 1600
            return cls._calculate_polynomial(cls.dataTerms['1600to1700'], t)
        elif 1700 <= year < 1800:
            t = y - 1700
            return cls._calculate_polynomial(cls.dataTerms['1700to1800'], t)
        elif 1800 <= year < 1860:
            t = y - 1800
            return cls._calculate_polynomial(cls.dataTerms['1800to1860'], t)
        elif 1860 <= year < 1900:
            t = y - 1860
            return cls._calculate_polynomial(cls.dataTerms['1860to1900'], t)
        elif 1900 <= year < 1920:
            t = y - 1900
            return cls._calculate_polynomial(cls.dataTerms['1900to1920'], t)
        elif 1920 <= year < 1941:
            t = y - 1920
            return cls._calculate_polynomial(cls.dataTerms['1920to1941'], t)
        elif 1941 <= year < 1961:
            t = y - 1950
            return cls._calculate_polynomial(cls.dataTerms['1941to1961'], t)
        elif 1961 <= year < 1986:
            t = y - 1975
            return cls._calculate_polynomial(cls.dataTerms['1961to1986'], t)
        elif 1986 <= year < 2005:
            t = y - 2000
            return cls._calculate_polynomial(cls.dataTerms['1986to2005'], t)
        elif 2005 <= year < 2050:
            t = y - 2000
            return cls._calculate_polynomial(cls.dataTerms['2005to2050'], t)
        elif 2050 <= year < 2150:
            return -20 + 32 * ((y - 1820) / 100) ** 2 - (Decimal('0.5628')) * (2150 - y)
        # for year >= 2150 or year < -500
        else:
            u = (y - 1820) / 100
            return -20 + 32 * u ** 2
    @classmethod
    def _canon_correction(
        cls,
        year: 'Union[str, int, float, Decimal]',
        month: 'Union[str, int, float, Decimal]'
    ) -> 'Decimal':
        year = Decimal(str(year))
        month = Decimal(str(month))
        y = year + (month - Decimal('0.5')) / 12
        if not (1955 <= year < 2005):
            return Decimal('-0.000012932') * (y - 1955) ** 2
        return Decimal('0')
    @classmethod
    def get_canon_delta_t(
        cls,
        year: 'Union[str, int, float, Decimal]',
        month: 'Union[str, int, float, Decimal]'
    ) -> 'Decimal':
        return cls.get_delta_t(year, month) + cls._canon_correction(year, month)
    @classmethod
    def _calculate_polynomial(cls, terms: 'list[str]', x: 'Decimal') -> 'Decimal':
        result = Decimal(0)
        for i, term in enumerate(terms):
            # handle terms containing inversed integers
            if '/' in term:
                numerator, denominator = term.split('/')
                result += (Decimal(numerator) * x ** i) / Decimal(denominator)
            else:
                result += Decimal(term) * x ** i
        return result

# Load the model data when the module is imported
NASA_Delta_T_Model._load_model_data()