from typing import (
    Any,
    Generator,
    Iterable,
    Optional,
    overload,
    Union,
    TYPE_CHECKING
)
from enum import Enum
from pathlib import Path
from dataclasses import (
    dataclass,
    field
)
from decimal import Decimal
import json

from stellive.core.source.ephemerids.DE441.common import (
    PlanetName,
    header_coordinate,
    header_units,
    FileNames,
    ASCII_FORMAT
)
from stellive.utils.path import fileSelector
from stellive.config.source.source_paths import SourcePaths

if TYPE_CHECKING:
    from _collections_abc import (
        dict_keys,
        dict_values,
        dict_items
    )
    from io import (
        TextIOWrapper,
        _WrappedBuffer
    )

class _HeaderGroup(Enum):
    CONSTANT_KEYS = '1040'
    CONSTANT_VALUES = '1041'
    COEFFICIENT_HEADER = '1050'

@dataclass(slots=True)
class _HeaderCoefficientData:
    planet: PlanetName
    """the name of planet of given coefficient data"""
    offset: str
    """location of data in chunk"""
    coefficient_number: str
    """the number of coefficient for one coordinate"""
    days: str
    """the number of subroutine of given one chunk"""
    coordinates: 'list[str]'
    """coordinates that this planet uses"""
    unit: 'str'
    """units that this planet uses"""
    @property
    def offsetNum(self) -> 'int':
        return int(self.offset)
    @property
    def coefficientNumber(self) -> 'int':
        """the number of coefficient for one coordinate"""
        return int(self.coefficient_number)
    @property
    def daysNum(self) -> 'int':
        return int(self.days)
    @property
    def chunkSize(self) -> 'int':
        return self.coefficientNumber * 3 * self.daysNum
    @property
    def chunkRange(self) -> 'slice':
        return slice(self.offsetNum - 1, self.offsetNum + self.chunkSize - 1)
class _CoefficientDataBuilder:
    @staticmethod
    def build(planet: 'PlanetName') -> '_HeaderCoefficientData':
        indexFile: 'Path' = SourcePaths.DE441ASCII.parsedSite / FileNames.COEFFICIENT_NAME
        if not indexFile.exists():
            _HeaderParser.parse()
        with open(indexFile, 'r', encoding='utf-8') as f:
            coefficientData: 'list[dict[str, Any]]' = json.load(f)
            for coefficient in coefficientData:
                if PlanetName(coefficient['planet']) == planet:
                    return _HeaderCoefficientData(
                        planet=PlanetName[planet.name],
                        offset=coefficient.get('offset', ''),
                        coefficient_number=coefficient.get('coefficient_number', ''),
                        days=coefficient.get('days', ''),
                        coordinates=coefficient.get('coordinates', ''),
                        unit=coefficient.get('unit', '')
                    )
        raise ValueError(f'Coefficient data for {planet.value} not found.')
class _HeaderParser:
    FILE_NAME: 'str' = 'header.441'
    @classmethod
    def _get_header(cls) -> 'str':
        headerFile: 'Path' = SourcePaths.DE441ASCII.downloadSite / cls.FILE_NAME
        if not headerFile.exists():
            raise FileNotFoundError(f'header file not found. please run <stellive.core.source.ephemerids.DE441.manager.DE441_Manager.fetch_files()> before run this method.')
        with open(headerFile, 'r') as f:
            return f.read()
    @classmethod
    def _parse_constant_keys(cls, lines: 'list[str]') -> 'list[str]':
        lines.pop(0)
        line = ' '.join(lines)
        result = line.split()
        result.pop(0)
        return result
    @classmethod
    def _parse_constant_values(cls, lines: 'list[str]') -> 'list[str]':
        lines.pop(0)
        line = ' '.join(lines)
        result = line.split()
        result.pop(0)
        return result
    @classmethod
    def _parse_coefficient_header(cls, lines: 'list[str]') -> 'list[tuple[str, str, str]]':
        filtered: 'list[list[str]]'= [line for line in [li.split() for li in lines] if line]
        filtered.pop(0)
        return [(planet, coefficientNum, days) for planet, coefficientNum, days in zip(*filtered)]
    @classmethod
    def _parse_coefficient(cls, lines: 'list[str]') -> 'list[_HeaderCoefficientData]':
        data: 'list[tuple[str, str, str]]' = cls._parse_coefficient_header(lines)
        result: 'list[_HeaderCoefficientData]' = []
        for planet, values in zip(PlanetName, data):
            offset, coefficientNum, days = values
            coefficient: '_HeaderCoefficientData' = _HeaderCoefficientData(planet, offset, coefficientNum, days, header_coordinate(planet), header_units(planet))
            result.append(coefficient)
        return result
    @classmethod
    def _parse_file(cls) -> 'dict[str, list[str]]':
        file = cls._get_header()
        result: 'dict[str, list[str]]' = {}
        groupNum: 'str' = '0'
        for line in file.splitlines():
            if line.startswith('GROUP'):
                groupNum = line.rsplit(maxsplit=1).pop()
                if groupNum not in result:
                    result[groupNum] = []
                result[groupNum].append(line)
            else:
                if groupNum == '0':
                    continue
                result[groupNum].append(line)
        return result
    @classmethod
    def _build_constants(cls, organizedHeader: 'dict[_HeaderGroup, list[str]]') -> 'dict[str, str]':
        keys: 'list[str]' = organizedHeader[_HeaderGroup.CONSTANT_KEYS]
        values: 'list[str]' = organizedHeader[_HeaderGroup.CONSTANT_VALUES]
        return dict(zip(keys, values))
    @classmethod
    def _write_constants(cls, constants: 'dict[str, str]') -> None:
        if not SourcePaths.DE441ASCII.parsedSite.exists():
            SourcePaths.DE441ASCII.parsedSite.mkdir(parents=True, exist_ok=True)
        with open(SourcePaths.DE441ASCII.parsedSite / FileNames.CONSTANT_NAME, 'w', encoding='utf-8') as f:
            json.dump(constants, f, indent=4)
    @classmethod
    def _write_coefficients(cls, coefficients: 'list[_HeaderCoefficientData]') -> None:
        if not SourcePaths.DE441ASCII.parsedSite.exists():
            SourcePaths.DE441ASCII.parsedSite.mkdir(parents=True, exist_ok=True)
        with open(SourcePaths.DE441ASCII.parsedSite / FileNames.COEFFICIENT_NAME, 'w', encoding='utf-8') as f:
            coefficientJson: 'list[dict[str, Any]]' = []
            for coefficient in coefficients:
                coefficientJson.append({
                    'planet': PlanetName[coefficient.planet.name].value,
                    'offset': coefficient.offset,
                    'coefficient_number': coefficient.coefficient_number,
                    'days': coefficient.days,
                    'coordinates': coefficient.coordinates,
                    'unit': coefficient.unit
                })
            json.dump(coefficientJson, f, indent=4, ensure_ascii=False)
    @classmethod
    def _organize(cls, parsedHeader: 'dict[str, list[str]]') -> None:
        result: 'dict[_HeaderGroup, list[str]]' = {}
        consts: 'dict[str, str]' = {}
        coefficients: 'list[_HeaderCoefficientData]' = []
        for groupNum, lines in parsedHeader.items():
                match groupNum:
                    case _HeaderGroup.CONSTANT_KEYS.value:
                        result[_HeaderGroup.CONSTANT_KEYS] = cls._parse_constant_keys(lines)
                    case _HeaderGroup.CONSTANT_VALUES.value:
                        result[_HeaderGroup.CONSTANT_VALUES] = cls._parse_constant_values(lines)
                    case _HeaderGroup.COEFFICIENT_HEADER.value:
                        coefficients = cls._parse_coefficient(lines)
                    case _:
                        continue
        consts = cls._build_constants(result)
        if consts:
            cls._write_constants(consts)
        if coefficients:
            cls._write_coefficients(coefficients)
    @classmethod
    def parse(cls) -> None:
        parsedHeader: 'dict[str, list[str]]' = cls._parse_file()
        cls._organize(parsedHeader)

@dataclass(slots=True)
class _DE441DataChunk:
    """this represent chunk of data(32-days coefficients data)"""
    name: 'str'
    dataAmounts: 'str'
    data: 'list[str]' = field(default_factory=list)
    def pop(self, index: int) -> str:
        return self.data.pop(index)
    def __iter__(self) -> 'Generator[str, None, None]':
        for line in self.data:
            yield line
    def __len__(self) -> int:
        return len(self.data)
    @overload
    def __getitem__(self, index: int) -> str: ...
    @overload
    def __getitem__(self, index: slice) -> list[str]: ...
    def __getitem__(self, index: 'Any'):
        if isinstance(index, int):
            return self.data[index]
        elif isinstance(index, slice):
            return self.data[index]
        else:
            raise TypeError('DE441DataGroup only supports integer and slice indexing.')
    def __setitem__(self, index: 'Any', value: 'Any') -> None:
        raise NotImplementedError('DE441DataGroup is immutable.')
    def append(self, value: 'Any') -> None:
        if isinstance(value, str):
            self.data.append(value)
        else:
            raise ValueError('Value must be a string.')
    def extend(self, value: 'Any') -> None:
        if isinstance(value, list):
            if value and isinstance(value[0], str):
                self.data.extend(value)
            else:
                raise ValueError('Values must be a list of strings.')
        else:
            raise ValueError('Values must be a list.')
class _DE441SourceOpener:
    """this represent one file of DE441 data file."""
    __slots__ = ('absPath', 'fileName', 'dataChunks')
    def __init__(self, file: 'Path') -> None:
        self.absPath: 'Path' = file
        self.fileName: 'str' = file.name
        lines: 'Generator[str, None, None]' = self._open_file()
        self.dataChunks: 'list[_DE441DataChunk]' = self._split_to_chunk(lines)
    def _open_file(self) -> 'Generator[str, None, None]':
        with open(self.absPath, 'r', encoding='utf-8') as f:
            for line in f.readlines():
                yield line
    def _split_to_chunk(self, lines: 'Generator[str, None, None]') -> 'list[_DE441DataChunk]':
        data: 'list[_DE441DataChunk]' = []
        currentGroup: 'Optional[_DE441DataChunk]' = None
        for line in lines:
            cols: 'list[str]' = [col for col in line.split() if col]
            match len(cols):
                # chunk name
                case 2:
                    currentGroup = _DE441DataChunk(name=cols[0], dataAmounts=cols[1])
                    data.append(currentGroup)
                # chunk data
                case 1 | 3:
                    if currentGroup is None:
                        continue
                    currentGroup.extend([self._normalize_data(col) for col in cols])
        return data
    @staticmethod
    def _normalize_data(data: 'str') -> 'str':
        data = data.replace('D', 'E')
        if not data.startswith('-') and not data.startswith('+'):
            data = '+' + data
        return data

@dataclass(slots=True)
class _DE441CoordinateData:
    """this represent one coordinate coefficient data."""
    coordinate: 'str'
    coefficients: 'list[str]'
    def append(self, coefficient: 'str') -> None:
        self.coefficients.append(coefficient)
    def extend(self, coefficients: 'list[str]') -> None:
        self.coefficients.extend(coefficients)
    def __str__(self) -> str:
        return SourcePaths.DE441ASCII.delimiter.join(self.coefficients)
    def __iter__(self) -> 'Generator[str, None, None]':
        for coefficient in self.coefficients:
            yield coefficient
class _DE441PlanetData:
    """this represent one planet data."""
    def __init__(self, planetData: 'PlanetName'):
        self.planet = planetData
        self.coefficientData: 'list[_DE441CoordinateData]' = []
        self.coordinateList: 'list[str]' = header_coordinate(self.planet)
    @property
    def planet(self) -> 'PlanetName':
        return self._planet
    @planet.setter
    def planet(self, value: 'Any') -> None:
        if isinstance(value, PlanetName):
            self._planet = value
        else:
            raise ValueError('Invalid planet value. Must be PlanetName or PlanetOrder.')
    def setCoefficients(self, attr: 'Union[str, int]', coefficients: 'list[str]') -> None:
        for index, coordData in enumerate(self.coefficientData):
            if attr == coordData.coordinate or attr == index:
                coordData.coefficients = coefficients
                break
        else:
            attr = self.coordinateList[attr] if isinstance(attr, int) else attr
            self.coefficientData.append(_DE441CoordinateData(attr, coefficients))
    def append(self, attr: 'Union[str, int]', coefficient: 'str') -> None:
        for index, coordData in enumerate(self.coefficientData):
            if attr == coordData.coordinate or attr == index:
                coordData.append(coefficient)
                break
        else:
            raise ValueError(f'given attribute {attr} is not found.')
    def extend(self, attr: 'Union[str, int]', coefficients: 'list[str]') -> None:
        for data in self.coefficientData:
            if data.coordinate == attr:
                data.extend(coefficients)
                break
        else:
            raise ValueError(f'given attribute {attr} is not found.')
    def set_Julian_Day_Range(self, jdBegin: 'str', jdEnd: 'str') -> None:
        self.jdBegin = jdBegin
        self.jdEnd = jdEnd
    def data_line(self) -> 'str':
        return SourcePaths.DE441ASCII.groupDelimiter.join((self._str_julian_day_range, self._str_coefficient))
    @property
    def _str_julian_day_range(self) -> 'str':
        return SourcePaths.DE441ASCII.delimiter.join((self.jdBegin, self.jdEnd))
    @property
    def _str_coefficient(self) -> 'str':
        coords: 'list[str]' = [str(dt) for dt in self.coefficientData]
        return SourcePaths.DE441ASCII.groupDelimiter.join(coords)

class _DE441ChunkSlicer:
    """this class split coefficient chunk into each planet's data"""
    MERCURY: '_HeaderCoefficientData'
    VENUS: '_HeaderCoefficientData'
    EARTH_MOON_BARYCENTER: '_HeaderCoefficientData'
    MARS: '_HeaderCoefficientData'
    JUPITER: '_HeaderCoefficientData'
    SATURN: '_HeaderCoefficientData'
    URANUS: '_HeaderCoefficientData'
    NEPTUNE: '_HeaderCoefficientData'
    PLUTO: '_HeaderCoefficientData'
    MOON: '_HeaderCoefficientData'
    SUN: '_HeaderCoefficientData'
    EARTH_NUTATIONS: '_HeaderCoefficientData'
    LUNAR_MANTLE_LIBRATION: '_HeaderCoefficientData'
    _initialized: 'bool' = False
    
    @classmethod
    def _initializer(cls) -> None:
        cls.MERCURY = _CoefficientDataBuilder.build(PlanetName.MERCURY)
        cls.VENUS = _CoefficientDataBuilder.build(PlanetName.VENUS)
        cls.EARTH_MOON_BARYCENTER = _CoefficientDataBuilder.build(PlanetName.EARTH_MOON_BARYCENTER)
        cls.MARS = _CoefficientDataBuilder.build(PlanetName.MARS)
        cls.JUPITER = _CoefficientDataBuilder.build(PlanetName.JUPITER)
        cls.SATURN = _CoefficientDataBuilder.build(PlanetName.SATURN)
        cls.URANUS = _CoefficientDataBuilder.build(PlanetName.URANUS)
        cls.NEPTUNE = _CoefficientDataBuilder.build(PlanetName.NEPTUNE)
        cls.PLUTO = _CoefficientDataBuilder.build(PlanetName.PLUTO)
        cls.MOON = _CoefficientDataBuilder.build(PlanetName.MOON)
        cls.SUN = _CoefficientDataBuilder.build(PlanetName.SUN)
        cls.EARTH_NUTATIONS = _CoefficientDataBuilder.build(PlanetName.EARTH_NUTATIONS)
        cls.LUNAR_MANTLE_LIBRATION = _CoefficientDataBuilder.build(PlanetName.LUNAR_MANTLE_LIBRATION)
        cls._initialized = True
    
    def __init__(self, group: '_DE441DataChunk') -> None:
        if not self._initialized:
            self._initializer()
        self.jdBegin, self.jdEnd = self._get_jd_range(group)
        self.data: 'list[_DE441PlanetData]' = self._slice_chunk_data(group)
        self.organizedData: 'dict[PlanetName, list[_DE441PlanetData]]' = self._organize_data(self.data)
        self.chunk: '_DE441DataChunk' = group
    @property
    def groupNumber(self) -> 'str':
        return self.chunk.name
    @classmethod
    def _get_jd_range(cls, dataChunk: '_DE441DataChunk') -> 'tuple[str, str]':
        jdBegin: 'str' = dataChunk[0]
        jdEnd: 'str' = dataChunk[1]
        return jdBegin, jdEnd

    def _get_data(self, planet: '_HeaderCoefficientData', group: '_DE441DataChunk') -> 'list[str]':
        return group[planet.chunkRange]

    def _slice_jd_range(
        self,
        planet: '_HeaderCoefficientData',
        jdBegin: 'str',
        jdEnd: 'str',
        sector: int = 0
    ) -> 'list[str]':
        begin: 'Decimal' = Decimal(jdBegin)
        end: 'Decimal' = Decimal(jdEnd)
        dayDiffs: 'Decimal' = end - begin
        dayStep: 'Decimal' = dayDiffs / planet.daysNum
        days: 'tuple[Decimal, Decimal]' = (begin + dayStep * sector, begin + dayStep * (sector + 1))
        sDays: 'list[str]' = [f'{day:0{ASCII_FORMAT.DATE_LENGTH - (1 if day > 0 else 0)}.1f}' for day in days]
        return [_DE441SourceOpener._normalize_data(day) for day in sDays]

    def _slice_subroutine(self, planet: '_HeaderCoefficientData', sector: int = 0, offset: 'int' = 0) -> 'slice':
        """this gives slice of single subroutine."""
        dataNums: int = planet.coefficientNumber * len(planet.coordinates)
        return slice(offset + dataNums * sector, offset +  dataNums * (sector + 1))
    def _slice_coefficient(self, planet: '_HeaderCoefficientData', offset: 'int' = 0) -> 'dict[str, slice]':
        """this gives slice of single subroutine."""
        result: 'dict[str, slice]' = {}
        for i, p in enumerate(planet.coordinates):
            result[p] = slice(
                offset + planet.coefficientNumber * i,
                offset + planet.coefficientNumber * (i + 1)
            )
        return result

    def _slice_chunk_data(self, chunk: '_DE441DataChunk') -> 'list[_DE441PlanetData]':
        """this gives list of planet data. this contains not only single planet data and duration data. it may contains subroutine data"""
        result: 'list[_DE441PlanetData]' = []
        jdBegin, jdEnd = self._get_jd_range(chunk)
        for planet in self._planets():
            # get a coefficient data of one planet from data chunk
            dataList: 'list[str]' = self._get_data(planet, chunk)
            # split a dataList into subroutine
            for sector in range(planet.daysNum):
                # create single subroutine instance
                data: '_DE441PlanetData' = _DE441PlanetData(planet.planet)
                # get a julian range of given subroutine
                subJDbegin, subJDend = self._slice_jd_range(planet, jdBegin, jdEnd, sector)
                # insert to result
                result.append(data)
                # instance data filling:
                # set julian range
                data.set_Julian_Day_Range(subJDbegin, subJDend)
                # get subroutine data lists
                subroutine: 'list[str]' = dataList[self._slice_subroutine(planet, sector)]
                # get a list of coordinates slicer to slice each coefficient from subroutine list
                coordSlicer: 'dict[str, slice]' = self._slice_coefficient(planet)
                for pl, sl in coordSlicer.items():
                    # slicing subroutine and save to each coordinate
                    data.setCoefficients(pl, subroutine[sl])
        return result
    def _organize_data(self, dataList: 'list[_DE441PlanetData]') -> 'dict[PlanetName, list[_DE441PlanetData]]':
        result: 'dict[PlanetName, list[_DE441PlanetData]]' = {}
        for data in dataList:
            if data.planet not in result:
                result[data.planet] = []
            result[data.planet].append(data)
        return result

    @classmethod
    def _planets(cls) -> 'list[_HeaderCoefficientData]':
        return [
            cls.MERCURY,
            cls.VENUS,
            cls.EARTH_MOON_BARYCENTER,
            cls.MARS,
            cls.JUPITER,
            cls.SATURN,
            cls.URANUS,
            cls.NEPTUNE,
            cls.PLUTO,
            cls.MOON,
            cls.SUN,
            cls.EARTH_NUTATIONS,
            cls.LUNAR_MANTLE_LIBRATION
        ]
    def keys(self) -> 'dict_keys[PlanetName, list[_DE441PlanetData]]':
        return self.organizedData.keys()
    def values(self) -> 'dict_values[PlanetName, list[_DE441PlanetData]]':
        return self.organizedData.values()
    def items(self) -> 'dict_items[PlanetName, list[_DE441PlanetData]]':
        return self.organizedData.items()

@dataclass(slots=True)
class _DE441ParsedSource:
    fileName: 'str'
    dataChunks: 'list[_DE441ChunkSlicer]' = field(default_factory=list)
    _count: 'int' = 0
    def append(self, chunk: '_DE441ChunkSlicer') -> None:
        self.dataChunks.append(chunk)
    def extend(self, chunks: 'list[_DE441ChunkSlicer]') -> None:
        self.dataChunks.extend(chunks)
    def __iter__(self) -> '_DE441ParsedSource':
        return self
    def __len__(self) -> int:
        return len(self.dataChunks)
    def __getitem__(self, index: int) -> '_DE441ChunkSlicer':
        return self.dataChunks[index]
    def __next__(self) -> '_DE441ChunkSlicer':
        if self._count < len(self.dataChunks):
            result: '_DE441ChunkSlicer' = self.dataChunks[self._count]
            self._count += 1
            return result
        else:
            self._count = 0
            raise StopIteration
    @property
    def jdBegin(self) -> 'str':
        # return first chunk's jul day begin
        return f'{Decimal(self.dataChunks[0].jdBegin):.1f}'
    @property
    def jdEnd(self) -> 'str':
        # return last chunk's jul day end
        return f'{Decimal(self.dataChunks[-1].jdEnd):.1f}'

class _DE441PlanetFile:
    def __init__(self, planet: 'PlanetName', fileName: 'str') -> None:
        self.planet: 'PlanetName' = planet
        self.fileName: 'str' = fileName
        self.fileObj: 'TextIOWrapper[_WrappedBuffer]' = open(self._get_file_path, 'w', encoding='utf-8')
    def close(self):
        self.fileObj.close()
    def write(self, s: 'str') -> None:
        self.fileObj.write(s)
    def writelines(self, lines: 'Iterable[str]') -> None:
        self.fileObj.writelines(lines)
    @property
    def _get_file_path(self) -> 'Path':
        path: 'Path' = SourcePaths.DE441ASCII.parsedSite / self.planet.value / self.fileName
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

class _DE441PlanetFileManager:
    HEADER_FORMAT: 'str' = 'Planet: {planet}, Coefficient: {coefficientNum}'
    def __init__(self, fileName: 'str') -> None:
        self.MERCURY: '_DE441PlanetFile' = _DE441PlanetFile(PlanetName.MERCURY, fileName)
        self.VENUS: '_DE441PlanetFile' = _DE441PlanetFile(PlanetName.VENUS, fileName)
        self.EARTH_MOON_BARYCENTER: '_DE441PlanetFile' = _DE441PlanetFile(PlanetName.EARTH_MOON_BARYCENTER, fileName)
        self.MARS: '_DE441PlanetFile' = _DE441PlanetFile(PlanetName.MARS, fileName)
        self.JUPITER: '_DE441PlanetFile' = _DE441PlanetFile(PlanetName.JUPITER, fileName)
        self.SATURN: '_DE441PlanetFile' = _DE441PlanetFile(PlanetName.SATURN, fileName)
        self.URANUS: '_DE441PlanetFile' = _DE441PlanetFile(PlanetName.URANUS, fileName)
        self.NEPTUNE: '_DE441PlanetFile' = _DE441PlanetFile(PlanetName.NEPTUNE, fileName)
        self.PLUTO: '_DE441PlanetFile' = _DE441PlanetFile(PlanetName.PLUTO, fileName)
        self.MOON: '_DE441PlanetFile' = _DE441PlanetFile(PlanetName.MOON, fileName)
        self.SUN: '_DE441PlanetFile' = _DE441PlanetFile(PlanetName.SUN, fileName)
        self.EARTH_NUTATIONS: '_DE441PlanetFile' = _DE441PlanetFile(PlanetName.EARTH_NUTATIONS, fileName)
        self.LUNAR_MANTLE_LIBRATION: '_DE441PlanetFile' = _DE441PlanetFile(PlanetName.LUNAR_MANTLE_LIBRATION, fileName)
    def _all_files(self) -> 'list[_DE441PlanetFile]':
        return [
            self.MERCURY,
            self.VENUS,
            self.EARTH_MOON_BARYCENTER,
            self.MARS,
            self.JUPITER,
            self.SATURN,
            self.URANUS,
            self.NEPTUNE,
            self.PLUTO,
            self.MOON,
            self.SUN,
            self.EARTH_NUTATIONS,
            self.LUNAR_MANTLE_LIBRATION
        ]
    def close(self) -> None:
        for file in self:
            file.close()
    def __iter__(self) -> 'Generator[_DE441PlanetFile, None, None]':
        yield from self._all_files()
    def __getitem__(self, key: Any) -> 'TextIOWrapper[_WrappedBuffer]':
        if isinstance(key, (str, int)):
            key = PlanetName(key)
        elif not isinstance(key, PlanetName):
            raise ValueError("invalid key type")
        for file in self:
            if file.planet == key:
                return file.fileObj
        raise ValueError("invalid key")
    def __enter__(self, *args, **kwargs) -> '_DE441PlanetFileManager':
        return self
    def __exit__(self, *args, **kwargs) -> None:
        self.close()
    def __del__(self) -> None:
        self.close()

class DE441Parser:
    DATA_FILE_HINT: 'str' = 'asc'
    @classmethod
    def _data_file_filter(cls, fileOrPathName: 'Union[str, Path]') -> 'bool':
        if isinstance(fileOrPathName, Path):
            fileOrPathName = fileOrPathName.name
        return fileOrPathName.startswith(cls.DATA_FILE_HINT)
    @classmethod
    def _parse_data_files(cls, files: 'list[Path]') -> 'Generator[_DE441SourceOpener, None, None]':
        for file in files:
            yield _DE441SourceOpener(file)
    @classmethod
    def _parse_data(cls, data: '_DE441SourceOpener') -> '_DE441ParsedSource':
        result: '_DE441ParsedSource' = _DE441ParsedSource(fileName=data.fileName)
        for chunk in data.dataChunks:
            result.append(_DE441ChunkSlicer(chunk))
        return result
    @classmethod
    def _parsing_data(cls, dataList: 'Generator[_DE441SourceOpener]') -> 'Generator[_DE441ParsedSource, None, None]':
        for data in dataList:
            yield cls._parse_data(data)
    @staticmethod
    def _get_saving_dir(planet: 'PlanetName') -> 'Path':
        path: 'Path' =  SourcePaths.DE441ASCII.parsedSite / planet.value
        path.mkdir(parents=True, exist_ok=True)
        return path
    @staticmethod
    def _get_file_name(data: '_DE441ParsedSource') -> 'str':
        return f'{data.jdBegin}-{data.jdEnd}.441'
    @classmethod
    def _store_data(cls, data: '_DE441ParsedSource') -> None:
        fileManager: '_DE441PlanetFileManager' = _DE441PlanetFileManager(cls._get_file_name(data))
        for chunk in data:
            for planet, planetData in chunk.items():
                file = fileManager[planet]
                for coefficient in planetData:
                    file.write(coefficient.data_line() + '\n')
        fileManager.close()
    @classmethod
    def parse(cls) -> None:
        SOURCE_DIR: 'Path' = SourcePaths.DE441ASCII.downloadSite
        if not (SourcePaths.DE441ASCII.parsedSite / FileNames.CONSTANT_NAME).exists() or not (SourcePaths.DE441ASCII.downloadSite / FileNames.COEFFICIENT_NAME).exists():
            _HeaderParser.parse()
        dataFiles: 'list[Path]' = fileSelector(SOURCE_DIR, cls._data_file_filter)
        openedDataGenerator: 'Generator[_DE441SourceOpener]' = cls._parse_data_files(dataFiles)
        parsedData: 'Generator[_DE441ParsedSource, None, None]' = cls._parsing_data(openedDataGenerator)
        for data in parsedData:
            cls._store_data(data)
        if not (SourcePaths.DE441ASCII.parsedSite / FileNames.FILE_INDEX_NAME).exists():
            _write_file_index()
            
def _write_file_index() -> None:
    import json
    import re
    result: 'dict[str, dict[str, str]]' = {}
    fNamePattern: 're.Pattern[str]' = re.compile(r'([-]?[\d]+[.]5)-([-]?[\d]+[.]5).441')
    for content in fileSelector(SourcePaths.DE441ASCII.parsedSite / PlanetName.VENUS.value, lambda p: p.endswith('.441') if isinstance(p, str) else p.name.endswith('.441')):
        fileName: 'Optional[re.Match[str]]' = fNamePattern.match(content.name)
        if fileName:
            result[fileName.group(1)] = {
                "begin": fileName.group(1),
                "end": fileName.group(2),
                "fileName": content.name
            }
    fKey = [Decimal(k) for k in result.keys()]
    fKey.sort()
    sortedResult: 'dict[str, dict[str, str]]' = {}
    for k in fKey:
        sortedResult[str(k)] = result.get(str(k), {})
    with open(SourcePaths.DE441ASCII.parsedSite / FileNames.FILE_INDEX_NAME, 'w', encoding='utf-8') as f:
        json.dump(sortedResult, f, indent=4)