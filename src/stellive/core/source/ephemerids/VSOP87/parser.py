from typing import (
    Any,
    Union,
    Generator,
    overload,
    Optional
)
from enum import Enum
import csv
from pathlib import Path 

from stellive.utils.path import (
    to_path,
    fileSelector
)
from stellive.config.source.source_paths import SourcePaths
from stellive.core.source.ephemerids.VSOP87.common import (
    VSOP87VersionName,
    VSOP87BodyName,
    VSOP87VariableName,
    FileSelector
)

class _VSOP87_Version(Enum):
    VSOP87 = 0
    VSOP87A = 1
    VSOP87B = 2
    VSOP87C = 3
    VSOP87D = 4
    VSOP87E = 5
    @classmethod
    def version_type(cls, version: 'int') -> 'VSOP87VersionName':
        try:
            match cls(version):
                case cls.VSOP87:
                    return VSOP87VersionName.VSOP87
                case cls.VSOP87A:
                    return VSOP87VersionName.VSOP87A
                case cls.VSOP87B:
                    return VSOP87VersionName.VSOP87B
                case cls.VSOP87C:
                    return VSOP87VersionName.VSOP87C
                case cls.VSOP87D:
                    return VSOP87VersionName.VSOP87D
                case cls.VSOP87E:
                    return VSOP87VersionName.VSOP87E
        except ValueError as e:
            raise ValueError("Invalid VSOP87 version.")
    @classmethod
    def version_name(cls, version: 'int') -> 'str':
        return cls.version_type(version).value

class _Body_Numbers:
    Mercury = 1
    Venus = 2
    Earth = 3
    """versions A-E"""
    Earth_Moon_Barycenter = 3
    """main version"""
    Mars = 4
    Jupiter = 5
    Saturn = 6
    Uranus = 7
    Neptune = 8
    Earth_Moon_Barycenter = 9
    """version A"""
    Sun = 9
    """version E"""
    @classmethod
    def body_type(
        cls,
        bodyNumber: 'int',
        version: 'Optional[Union[int, str, _VSOP87_Version]]' = None
    ) -> 'VSOP87BodyName':
        if isinstance(version, str) and version.isnumeric():
            version = int(version)
        if bodyNumber == cls.Mercury:
            return VSOP87BodyName.MERCURY
        elif bodyNumber == cls.Venus:
            return VSOP87BodyName.VENUS
        elif bodyNumber == cls.Earth:
            if version is not None and (_VSOP87_Version(version) == _VSOP87_Version.VSOP87):
                return VSOP87BodyName.EARTH_MOON_BARYCENTER
            else:
                return VSOP87BodyName.EARTH
        elif bodyNumber == cls.Mars:
            return VSOP87BodyName.MARS
        elif bodyNumber == cls.Jupiter:
            return VSOP87BodyName.JUPITER
        elif bodyNumber == cls.Saturn:
            return VSOP87BodyName.SATURN
        elif bodyNumber == cls.Uranus:
            return VSOP87BodyName.URANUS
        elif bodyNumber == cls.Neptune:
            return VSOP87BodyName.NEPTUNE
        elif bodyNumber == cls.Sun:
            if version is not None and (_VSOP87_Version(version) == _VSOP87_Version.VSOP87A):
                return VSOP87BodyName.EARTH_MOON_BARYCENTER
            else:
                return VSOP87BodyName.SUN
        else:
            raise ValueError("Invalid body number.")
    @classmethod
    def body_name(
        cls,
        bodyNumber: 'int',
        version: 'Optional[Union[int, str, _VSOP87_Version]]' = None
    ) -> 'str':
        return cls.body_type(bodyNumber, version).value

class _Body_Code(Enum):
    """
    this class contains planet's code name.
    planet code name used in VSOP87 original file's extension.
    to distinguish the file, we use this to classify planet.
    """
    MERCURY = 'mer'
    VENUS = 'ven'
    EARTH = 'ear'
    EARTH_MOON_BARYCENTER = 'emb'
    MARS = 'mar'
    JUPITER = 'jup'
    SATURN = 'sat'
    URANUS = 'ura'
    NEPTUNE = 'nep'
    SUN = 'sun'
    @classmethod
    def is_body_code(cls, code: 'str') -> bool:
        try:
            cls(code)
            return True
        except ValueError as e:
            return False

class _EllipticCoordinates(Enum):
    """main version"""
    SEMI_MAJOR_AXIS = 1
    MEAN_LONGITUDE = 2
    k = 3
    h = 4
    q = 5
    p = 6
    @classmethod
    def var_type(cls, var: 'int') -> 'VSOP87VariableName':
        try:
            match cls(var):
                case cls.SEMI_MAJOR_AXIS:
                    return VSOP87VariableName.SEMI_MAJOR_AXIS
                case cls.MEAN_LONGITUDE:
                    return VSOP87VariableName.MEAN_LONGITUDE
                case cls.k:
                    return VSOP87VariableName.K
                case cls.h:
                    return VSOP87VariableName.H
                case cls.q:
                    return VSOP87VariableName.Q
                case cls.p:
                    return VSOP87VariableName.P
        except ValueError as e:
            raise ValueError("Invalid variable number.")
    @classmethod
    def var_name(cls, var: 'int') -> 'str':
        return cls.var_type(var).value

class _RectangularCoordinates(Enum):
    """version A, C, E"""
    X = 1
    Y = 2
    Z = 3
    @classmethod
    def var_type(cls, var: 'int') -> 'VSOP87VariableName':
        try:
            match cls(var):
                case cls.X:
                    return VSOP87VariableName.X
                case cls.Y:
                    return VSOP87VariableName.Y
                case cls.Z:
                    return VSOP87VariableName.Z
        except ValueError as e:
            raise ValueError("Invalid variable number.")
    @classmethod
    def var_name(cls, var: 'int') -> 'str':
        return cls.var_type(var).value

class _SphericalCoordinates(Enum):
    """version B, D"""
    LONGITUDE = 1
    LATITUDE = 2
    RADIUS = 3
    @classmethod
    def var_type(cls, var: 'int') -> 'VSOP87VariableName':
        try:
            match cls(var):
                case cls.LONGITUDE:
                    return VSOP87VariableName.LONGITUDE
                case cls.LATITUDE:
                    return VSOP87VariableName.LATITUDE
                case cls.RADIUS:
                    return VSOP87VariableName.RADIUS
        except ValueError as e:
            raise ValueError("Invalid variable number.")
    @classmethod
    def var_name(cls, var: 'int') -> 'str':
        return cls.var_type(var).value

class _VSOP87_Variables:
    @staticmethod
    def var_type(
        variableNumber: 'int',
        version: 'Optional[Union[int, str, _VSOP87_Version]]' = None
    ) -> 'VSOP87VariableName':
        if isinstance(version, str) and version.isnumeric():
            version = int(version)
        if version is not None and (_VSOP87_Version(version) in (_VSOP87_Version.VSOP87A, _VSOP87_Version.VSOP87C, _VSOP87_Version.VSOP87E)):
            return _RectangularCoordinates.var_type(variableNumber)
        elif version is not None and (_VSOP87_Version(version) in (_VSOP87_Version.VSOP87B, _VSOP87_Version.VSOP87D)):
            return _SphericalCoordinates.var_type(variableNumber)
        else:
            return _EllipticCoordinates.var_type(variableNumber)
    @classmethod
    def var_name(
        cls,
        variableNumber: 'int',
        version: 'Optional[Union[int, str, _VSOP87_Version]]' = None
    ) -> 'str':
        return cls.var_type(variableNumber, version).value

class _VSOP87DataTerm:
    __slots__ = ('_version', '_body', '_variable', '_alpha', '_termNumber', '_termA', '_termB', '_termC', 'versionType', 'bodyType', 'variableType', 'versionName', 'bodyName', 'variableName')
    FILE_DESC: 'str' = 'version:{VERSION_NAME}, body: {BODY_NAME}, variable: {VARIABLE_NAME}, for T ** alpha * A * cos(B + C * T)'
    HEADER_TERMS: 'str' = SourcePaths.VSOP87.delimiter.join(['Alpha', 'Rank', 'A', 'B', 'C'])

    @overload
    def __init__(self, line: 'str') -> None:...
    @overload
    def __init__(self, line: 'list[str]') -> None:...
    def __init__(self, *args, **kwargs) -> None:
        argNums = len(args) + len(kwargs)
        if argNums == 1:
            arg = args[0] if args else None
            arg = kwargs.get('line', arg)
            if isinstance(arg, str):
                self._from_string(arg)
            elif isinstance(arg, list):
                self._from_list(arg)
            else:
                raise ValueError(f"Invalid argument type: expect 1 str or list[str], got {type(arg)} in {args}, {kwargs}")
        else:
            raise ValueError(f"Invalid arguments. expect 1 argument, got {argNums}: {args}, {kwargs}")
    def _from_string(self, line: 'str') -> None:
        self._from_list(line.split())
    def _from_list(self, line: 'list[str]') -> None:
        # col 0: version, body, variable, alpha
        fourDigitCode: 'str' = line[0]
        """0000: VSOP87Version, BodyCode, VariableCode, alpha"""
        self.version = fourDigitCode[0]             # type: ignore
        self.body = fourDigitCode[1]                # type: ignore
        self.variable = fourDigitCode[2]            # type: ignore
        self.alpha = fourDigitCode[3]
        # col 1: row number
        self.termNumber = line[1]
        # col last 3: coefficients for A, B, C in A * cos(B + C * T)
        self.termA = line[-3]
        self.termB = line[-2]
        self.termC = line[-1]
        # additional types and type name
        self.versionType: 'VSOP87VersionName' = _VSOP87_Version.version_type(self.version)
        self.bodyType: 'VSOP87BodyName' = _Body_Numbers.body_type(self.body, self.version)
        self.variableType: 'VSOP87VariableName' = _VSOP87_Variables.var_type(self.variable, self.version)
        self.versionName: 'str' = _VSOP87_Version.version_name(self.version)
        self.bodyName: 'str' = _Body_Numbers.body_name(self.body, self.version)
        self.variableName: 'str' = _VSOP87_Variables.var_name(self.variable, self.version)
    @property
    def version(self) -> 'int':
        return self._version
    @version.setter
    def version(self, value: 'Any') -> None:
        if isinstance(value, str) and value.isnumeric():
            self._version = int(value)
        elif isinstance(value, int):
            self._version = value
        else:
            raise ValueError(f'Invalid value: {value} for attribute version')
    @property
    def body(self) -> 'int':
        return self._body
    @body.setter
    def body(self, value: 'Any') -> None:
        if isinstance(value, str) and value.isnumeric():
            self._body = int(value)
        elif isinstance(value, int):
            self._body = value
        else:
            raise ValueError(f'Invalid value: {value} for attribute body')
    @property
    def variable(self) -> 'int':
        return self._variable
    @variable.setter
    def variable(self, value: 'Any') -> None:
        if isinstance(value, str) and value.isnumeric():
            self._variable = int(value)
        elif isinstance(value, int):
            self._variable = value
        else:
            raise ValueError(f'Invalid value: {value} for attribute variable')
    @property
    def alpha(self) -> 'str':
        return self._alpha
    @alpha.setter
    def alpha(self, value: 'Any') -> None:
        if isinstance(value, str):
            self._alpha = value
        elif isinstance(value, (int)):
            self._alpha = str(value)
        elif isinstance(value, float):
            self._alpha = str(int(value))
        else:
            raise ValueError(f'Invalid value: {value} for attribute alpha')
    @property
    def termNumber(self) -> 'str':
        return self._termNumber
    @termNumber.setter
    def termNumber(self, value: 'Any') -> None:
        if isinstance(value, str):
            self._termNumber = value
        elif isinstance(value, int):
            self._termNumber = str(value)
        elif isinstance(value, float):
            self._termNumber = str(int(value))
        else:
            raise ValueError(f'Invalid value: {value} for attribute termNumber')
    @property
    def termA(self) -> 'str':
        return self._termA
    @termA.setter
    def termA(self, value: 'Any') -> None:
        if isinstance(value, str):
            self._termA = value
        elif isinstance(value, (int, float)):
            self._termA = str(value)
        else:
            raise ValueError(f'Invalid value: {value} for attribute termA')
    @property
    def termB(self) -> 'str':
        return self._termB
    @termB.setter
    def termB(self, value: 'Any') -> None:
        if isinstance(value, str):
            self._termB = value
        elif isinstance(value, (int, float)):
            self._termB = str(value)
        else:
            raise ValueError(f'Invalid value: {value} for attribute termB')
    @property
    def termC(self) -> 'str':
        return self._termC
    @termC.setter
    def termC(self, value: 'Any') -> None:
        if isinstance(value, str):
            self._termC = value
        elif isinstance(value, (int, float)):
            self._termC = str(value)
        else:
            raise ValueError(f'Invalid value: {value} for attribute termC')

    @property
    def header(self) -> 'str':
        fileDesc: 'str' = f'\n{SourcePaths.VSOP87.headerIndicator} '.join([
            self.FILE_DESC.format(
                VERSION_NAME=self.versionName,
                BODY_NAME=self.bodyName,
                VARIABLE_NAME=self.variableName
            ),
            self.HEADER_TERMS
            ]
        )
        return f'{SourcePaths.VSOP87.headerIndicator} ' + fileDesc
    @property
    def data(self) -> 'list[str]':
        return [
            self.alpha,
            self.termNumber,
            self.termA,
            self.termB,
            self.termC
        ]
    @property
    def dataString(self) -> 'str':
        return SourcePaths.VSOP87.delimiter.join(self.data)

class VSOP87DataParser:
    SOURCE_DELIMITER: 'str' = ' '
    """Delimiter for original VSOP87 source file"""
    SOURCE_HEADER_HINT: 'str' = 'VSOP'
    @classmethod
    def _is_header(cls, line: 'str') -> bool:
        return line.startswith(cls.SOURCE_HEADER_HINT)
    @classmethod
    def _open_file(cls, file: 'Path') -> 'Generator[list[str], None, None]':
        if not file.exists():
            raise ValueError(f"Invalid file: {file}. file not found")
        with open(file, 'r', encoding='utf-8') as f:
            reader = csv.reader(f, delimiter = cls.SOURCE_DELIMITER)
            for row in reader:
                yield [col for col in row if col]
    @classmethod
    def _parse_file(cls, file: 'Path') -> 'list[_VSOP87DataTerm]':
        data: 'list[_VSOP87DataTerm]' = []
        for line in cls._open_file(file):
            if cls._is_header(line[0]):
                continue
            else:
                data.append(_VSOP87DataTerm(line))
        return data
    @staticmethod
    def _file_filter(file: 'Union[str, Path]') -> 'bool':
        file = to_path(file)
        return file.exists() and\
            file.name.startswith("VSOP87") and\
            _Body_Code.is_body_code(file.suffix[1:])
    @staticmethod
    def _indexing_data(data: 'list[_VSOP87DataTerm]') -> 'dict[str, list[_VSOP87DataTerm]]':
            result: 'dict[str, list[_VSOP87DataTerm]]' = {}
            for line in data:
                if line.variableName not in result:
                    result[line.variableName] = []
                result[line.variableName].append(line)
            return result
    @classmethod
    def _write_data(cls, data: 'list[_VSOP87DataTerm]') -> None:
            indexedData: 'dict[str, list[_VSOP87DataTerm]]' = cls._indexing_data(data)
            for dataList in indexedData.values():
                info: '_VSOP87DataTerm' = dataList[0]
                dataDir: 'Path' = FileSelector.get_dir(
                    version=info.versionType,
                    body=info.bodyType
                )
                dataDir.mkdir(parents=True, exist_ok=True)
                filePath: 'Path' = FileSelector.get_path(
                    version=info.versionType,
                    body=info.bodyType,
                    variable=info.variableType
                )
                with open(filePath, 'w', encoding='utf-8') as f:
                    f.write(f'{info.header}\n')
                    for line in dataList:
                        f.write(line.dataString + '\n')
    @classmethod
    def _parse_and_store(cls, fileList: 'list[Path]') -> None:
        for file in fileList:
            dataList: 'list[_VSOP87DataTerm]' = cls._parse_file(file)
            if len(dataList) == 0:
                continue
            cls._write_data(dataList)
    @classmethod
    def parse(cls) -> None:
        SOURCE_DIR: 'Path' = SourcePaths.VSOP87.downloadSite
        dataFiles: 'list[Path]' = fileSelector(SOURCE_DIR, cls._file_filter)
        cls._parse_and_store(dataFiles)