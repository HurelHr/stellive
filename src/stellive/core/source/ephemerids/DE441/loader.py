from typing import (
    Any,
    Iterable,
    Union,
    TYPE_CHECKING
)
from os.path import join
from decimal import Decimal
import json

from stellive.config.source.source_paths import SourcePaths
from stellive.core.time import Julian
from stellive.core.source.ephemerids.DE441.common import (
    PlanetName,
    FileNames,
    ASCII_FORMAT
)

if TYPE_CHECKING:
    from stellive.core.time._types import JulianAble

def _get_index() -> 'dict[str, dict[str, str]]':
    with open(join(SourcePaths.DE441ASCII.downloadSite, FileNames.FILE_INDEX_NAME), 'r', encoding='utf-8') as f:
        index = json.load(f)
    return index
def _get_Index_instances() -> 'dict[str, _Index]':
    result: 'dict[str, _Index]' = {}
    for key, value in _get_index().items():
        result[key] = _Index(value)
    return result
def _get_header() -> 'list[dict[str, Any]]':
    with open(join(SourcePaths.DE441ASCII.parsedSite, FileNames.COEFFICIENT_NAME), 'r', encoding='utf-8') as f:
        header = json.load(f)
    return header
def _get_Header_instances() -> 'dict[PlanetName, _Header]':
    result: 'dict[PlanetName, _Header]' = {}
    for value in _get_header():
        header = _Header(value)
        result[header.planet] = header
    return result

class _Index:
    __slots__ = ('_data', 'begin', 'end', 'fileName')
    def __init__(self, data: 'dict[str, str]') -> None:
        self._data = data
        self.begin = Decimal(data['begin'])
        self.end = Decimal(data['end'])
        self.fileName = data['fileName']
    def index_path(self, planet: 'PlanetName') -> 'str':
        return join(SourcePaths.DE441ASCII.downloadSite, planet.value, self.fileName)

class _FileSelector:
    INDEX_FILE: 'dict[str, _Index]' = _get_Index_instances()
    @classmethod
    def get_index(cls, jd: 'Union[float, int, Decimal, str, Julian]') -> '_Index':
        if not isinstance(jd, Julian):
            jd = Julian(jd)
        for value in cls.INDEX_FILE.values():
            if value.begin <= jd.days <= value.end:
                return value
        raise ValueError(f'given julian days {jd} out of range.')
    @classmethod
    def get_ASCII_file_path(cls, planet: 'PlanetName', jd: 'Union[float, int, Decimal, str, Julian]') -> 'str':
        return join(SourcePaths.DE441ASCII.downloadSite, planet.value, cls.get_index(jd).fileName)

class _Header:
    def __init__(self, data: 'dict[str, Any]') -> None:
        self.planet = data['planet']
        self.offset = data['offset']
        self.coefficient_number = data['coefficient_number']
        self.days = data['days']
        self.coordinates = data['coordinates']
        self.unit = data['unit']
        
    @property
    def planet(self) -> 'PlanetName':
        return self._planet
    @planet.setter
    def planet(self, value: 'Any') -> None:
        if isinstance(value, str):
            self._planet = PlanetName(value)
        elif isinstance(value, PlanetName):
            self._planet = value
        else:
            raise ValueError(f'incompatible type: {value} for planet. expect: str, {type(value)}')
    @property
    def offset(self) -> 'int':
        return self._offset
    @offset.setter
    def offset(self, value: 'Any') -> None:
        if isinstance(value, str):
            self._offset = int(value)
        elif isinstance(value, int):
            self._offset = value
        else:
            raise ValueError(f'incompatible type: {value} for offset. expect: str, {type(value)}')
    @property
    def coefficient_number(self) -> 'int':
        return self._coefficient_number
    @coefficient_number.setter
    def coefficient_number(self, value: 'Any') -> None:
        if isinstance(value, str):
            self._coefficient_number = int(value)
        elif isinstance(value, int):
            self._coefficient_number = value
        else:
            raise ValueError(f'incompatible type: {value} for coefficient_number. expect: str, {type(value)}')
    @property
    def days(self) -> 'int':
        return self._days
    @days.setter
    def days(self, value: 'Any') -> None:
        if isinstance(value, str):
            self._days = int(value)
        elif isinstance(value, int):
            self._days = value
        else:
            raise ValueError(f'incompatible type: {value} for days. expect: str, {type(value)}')
    @property
    def coordinates(self) -> 'list[str]':
        return self._coordinates
    @coordinates.setter
    def coordinates(self, value: 'Any') -> None:
        if isinstance(value, (list, tuple)):
            self._coordinates = [value if isinstance(value, str) else str(value) for value in value]
        else:
            raise ValueError(f'incompatible type: {value} for coordinates. expect: str, {type(value)}')
    @property
    def unit(self) -> 'str':
        return self._unit
    @unit.setter
    def unit(self, value: 'Any') -> None:
        if isinstance(value, str):
            self._unit = value
        else:
            raise ValueError(f'incompatible type: {value} for unit. expect: str, {type(value)}')

class _HeaderSelector:
    HEADERS: 'dict[PlanetName, _Header]' = _get_Header_instances()
    @classmethod
    def get_header(cls, planet: 'PlanetName') -> '_Header':
        return cls.HEADERS[planet]

class DE441Coefficient:
    __slots__ = ('_coefficientName', '_coefficientList')
    def __init__(self, coefficientName: 'str', coefficientList: 'Iterable[Union[str, int, float, Decimal]]') -> None:
        self.coefficientName = coefficientName
        self.coefficientList = coefficientList          # type: ignore
    @property
    def coefficientName(self) -> 'str':
        return self._coefficientName
    @coefficientName.setter
    def coefficientName(self, value: 'Any') -> None:
        if isinstance(value, str):
            self._coefficientName = value
        else:
            raise ValueError(f'value {value} is not compatible for coefficient name')
    @property
    def coefficientList(self) -> 'list[Decimal]':
        return self._coefficientList
    @coefficientList.setter
    def coefficientList(self, value: 'Any') -> None:
        if isinstance(value, (list, tuple)):
            self._coefficientList: 'list[Decimal]' = [
                self._type_normalizer(
                    coefficient,
                    f'value {coefficient} is not compatible for coefficient list'
                )
                for coefficient in value
            ]
        else:
            if hasattr(self, '_coefficientList'):
                self._coefficientList.append(
                    self._type_normalizer(
                        value,
                        f'value {value} is not compatible for coefficient list'
                    )
                )
            else:
                raise ValueError(f'value {value} is not compatible for coefficient list')
    @staticmethod
    def _type_normalizer(value: 'Any', msg: 'str' = '') -> 'Decimal':
        if isinstance(value, Decimal):
            return value
        elif isinstance(value, (str, int)):
            return Decimal(value)
        elif isinstance(value, float):
            return Decimal(str(value))
        else:
            raise ValueError(msg if msg else f'value {value} is not support.')

class DE441Term:
    __slots__ = ('coefficients', '_jdBegin', '_jdEnd', 'planet', '_jd', '_header', '_file')
    def __init__(self, planet: 'PlanetName', julDays: 'JulianAble'):
        self.planet: 'PlanetName' = planet
        self.julian = julDays        # type: ignore
        self._header: '_Header' = self._get_header(self.planet)
        self._file: '_Index' = self._get_file(self.julian)
        self.coefficients: 'list[DE441Coefficient]' = []
        self._parse()
    @staticmethod
    def _get_header(planet: 'PlanetName') -> '_Header':
        return _HeaderSelector.get_header(planet)
    @staticmethod
    def _get_file(jd: 'Union[float, int, Decimal, str, Julian]') -> '_Index':
        return _FileSelector.get_index(jd)
    @property
    def _cursor(self) -> 'slice':
        sector: 'int' = self._sector
        lineLength: 'int' = self._lineLength
        
        begin: 'int' = (lineLength + 1) * int(sector)
        end: 'int' = begin + lineLength
        
        return slice(begin, end, lineLength - 1)
    @property
    def _lineLength(self) -> 'int':
        return 2 * ASCII_FORMAT.DATE_LENGTH + 1 + 1\
            + ASCII_FORMAT.DATA_LENGTH * self._header.coefficient_number * len(self._header.coordinates)\
            + (self._header.coefficient_number - 1) * len(self._header.coordinates)\
            + (len(self._header.coordinates) - 1)\
            + 1
    @property
    def _sector(self) -> 'int':
        subRoutine: 'int' = ASCII_FORMAT.SOURCE_CHUNK_DATE_TERM // self._header.days
        jdOffset: 'Decimal' = self.julian.days - self._file.begin
        sector: 'Decimal' = jdOffset // subRoutine
        return int(sector)
    @property
    def _get_file_line(self) -> 'str':
        with open(self._file.index_path(self.planet), 'r', encoding='utf-8') as f:
            cur = self._cursor
            f.seek(cur.start)
            raw_line: 'str' = f.read(cur.step)
            if len(raw_line) != cur.step:
                raise IOError(f'OS I/O Stream corrupted. Expected {cur.step} bytes, but read {len(raw_line)} bytes.')
            return raw_line

    def _parse(self) -> None:
        line: 'str' = self._get_file_line
        data: 'list[str]' = line.split(SourcePaths.DE441ASCII.groupDelimiter)
        jRange: 'str' = data.pop(0)
        self.jdBegin, self.jdEnd = jRange.split(SourcePaths.DE441ASCII.delimiter)   # type: ignore
        for cName, cValues in zip(self._header.coordinates, data):
            self.coefficients.append(
                DE441Coefficient(
                    coefficientName=cName,
                    coefficientList=cValues.split(SourcePaths.DE441ASCII.delimiter)
                )
            )
    @property
    def julian(self) -> 'Julian':
        return self._jd
    @julian.setter
    def julian(self, value: 'Any') -> None:
            self._jd = self._julian_type_normalizer(value)
    @property
    def jdBegin(self) -> 'Julian':
        return self._jdBegin
    @jdBegin.setter
    def jdBegin(self, value: 'Any') -> None:
        self._jdBegin = self._julian_type_normalizer(value)
    @property
    def jdEnd(self) -> 'Julian':
        return self._jdEnd
    @jdEnd.setter
    def jdEnd(self, value: 'Any') -> None:
        self._jdEnd = self._julian_type_normalizer(value)
    @staticmethod
    def _julian_type_normalizer(value: 'Any') -> 'Julian':
        if isinstance(value, Julian):
            return value
        elif isinstance(value, (str, int, Decimal)):
            return Julian(value)
        elif isinstance(value, float):
            return Julian(str(value))
        else:
            raise TypeError(f'type not supported for julian. expect Julian, str, int, float, Decimal but got {type(value)} from {value}')
    def values(self) -> 'list[DE441Coefficient]':
        return self.coefficients
    def keys(self) -> 'list[str]':
        return [coefficient.coefficientName for coefficient in self.coefficients]
    def items(self) -> 'list[tuple[str, DE441Coefficient]]':
        return [(coefficient.coefficientName, coefficient) for coefficient in self.coefficients]
    def __getitem__(self, key: 'Any') -> 'DE441Coefficient':
        if isinstance(key, str):
            for coefficient in self.coefficients:
                if coefficient.coefficientName == key:
                    return coefficient
            raise KeyError(f'key {key} not found.')
        elif isinstance(key, int):
            return self.coefficients[key]
        else:
            raise TypeError('key must be str or int.')