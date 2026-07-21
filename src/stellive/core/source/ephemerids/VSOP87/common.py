from typing import (
    Union,
    TYPE_CHECKING
)
from enum import Enum

from stellive.config.source.source_paths import SourcePaths

if TYPE_CHECKING:
    from pathlib import Path

class VSOP87VersionName(Enum):
    VSOP87 = 'VSOP87'
    VSOP87A = 'VSOP87A'
    VSOP87B = 'VSOP87B'
    VSOP87C = 'VSOP87C'
    VSOP87D = 'VSOP87D'
    VSOP87E = 'VSOP87E'

class VSOP87BodyName(Enum):
    MERCURY = 'Mercury'
    VENUS = 'Venus'
    EARTH = 'Earth'
    MARS = 'Mars'
    JUPITER = 'Jupiter'
    SATURN = 'Saturn'
    URANUS = 'Uranus'
    NEPTUNE = 'Neptune'
    SUN = 'Sun'
    EARTH_MOON_BARYCENTER = 'Earth Moon Barycenter'

class VSOP87VariableName(Enum):
    SEMI_MAJOR_AXIS = 'semi major axis'
    MEAN_LONGITUDE = 'mean longitude'
    K = 'k'
    H = 'h'
    Q = 'q'
    P = 'p'
    X = 'X'
    Y = 'Y'
    Z = 'Z'
    LONGITUDE = 'longitude'
    LATITUDE = 'latitude'
    RADIUS = 'radius'
    

class FileSelector:
    FILE_FORMAT: 'str' = '{VAR_NAME}.{EXTENSION}'
    @classmethod
    def get_path(
        cls,
        version: 'Union[str, VSOP87VersionName]',
        body: 'Union[str, VSOP87BodyName]',
        variable: 'Union[str, VSOP87VariableName]'
    ) -> 'Path':
        if isinstance(version, str):
            version = VSOP87VersionName(version)
        if isinstance(body, str):
            body = VSOP87BodyName(body)
        if isinstance(variable, str):
            variable = VSOP87VariableName(variable)
        return SourcePaths.VSOP87.parsedSite / version.value / body.value / cls.FILE_FORMAT.format(
                VAR_NAME=variable.value,
                EXTENSION=SourcePaths.VSOP87.extension
            )
    @classmethod
    def get_dir(
        cls,
        version: 'Union[str, VSOP87VersionName]',
        body: 'Union[str, VSOP87BodyName]'
    ) -> 'Path':
        if isinstance(version, str):
            version = VSOP87VersionName(version)
        if isinstance(body, str):
            body = VSOP87BodyName(body)
        return SourcePaths.VSOP87.parsedSite / version.value / body.value
