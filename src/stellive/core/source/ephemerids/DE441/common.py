from typing import (
    Any
)
from enum import (
    Enum,
    auto
)

class JPLPlanetNum(Enum):
    MERCURY = 0
    VENUS = auto()
    EARTH_MOON_BARYCENTER = auto()
    MARS = auto()
    JUPITER = auto()
    SATURN = auto()
    URANUS = auto()
    NEPTUNE = auto()
    PLUTO = auto()
    MOON = auto()
    """(geocentric)"""
    SUN = auto()
    EARTH_NUTATIONS = auto()
    """nutations in longitude and obliquity (IAU 1980 model)"""
    LUNAR_MANTLE_LIBRATION = auto()
    LUNAR_MANTLE_ANGULAR_VELOCITY = auto()
    TT_TDB = auto()

class PlanetName(Enum):
    MERCURY = 'Mercury'
    VENUS = 'Venus'
    EARTH_MOON_BARYCENTER = 'Earth Moon Barycenter'
    MARS = 'Mars'
    JUPITER = 'Jupiter'
    SATURN = 'Saturn'
    URANUS = 'Uranus'
    NEPTUNE = 'Neptune'
    PLUTO = 'Pluto'
    MOON = 'Moon'
    """(geocentric)"""
    SUN = 'Sun'
    EARTH_NUTATIONS = 'Earth nutations'
    """nutations in longitude and obliquity (IAU 1980 model)"""
    LUNAR_MANTLE_LIBRATION = 'Lunar mantle libration'
    LUNAR_MANTLE_ANGULAR_VELOCITY = 'Lunar mantle angular velocity'
    TT_TDB = 'TT - TDB'
    """(at geocenter)"""
    @classmethod
    def _missing_(cls, value: 'Any') -> 'PlanetName':
        if isinstance(value, (str, int)):
            for index, member in enumerate(cls):
                if member.value == value or index == value:
                    return member
        raise ValueError(f'{value} is not a valid {cls.__name__}')

def header_coordinate(planet: 'PlanetName') -> 'list[str]':
    match planet:
        case PlanetName.EARTH_NUTATIONS:
            return ['dψ','dε']
        case PlanetName.LUNAR_MANTLE_LIBRATION:
            return ['φ','θ','ψ']
        case PlanetName.LUNAR_MANTLE_ANGULAR_VELOCITY:
            return ['ωx','ωy','ωz']
        case PlanetName.TT_TDB:
            return ['s']
        case _:
            return ['x', 'y', 'z']
def header_units(planet: 'PlanetName') -> 'str':
    match planet:
        case PlanetName.EARTH_NUTATIONS | PlanetName.LUNAR_MANTLE_LIBRATION:
            return 'rad'
        case PlanetName.LUNAR_MANTLE_ANGULAR_VELOCITY:
            return 'rad/s'
        case PlanetName.TT_TDB:
            return 's'
        case _:
            return 'km'

class FileNames:
    CONSTANT_NAME: 'str' = 'constant.json'
    COEFFICIENT_NAME: 'str' = 'coefficient.json'
    FILE_INDEX_NAME: 'str' = 'index.json'

class ASCII_FORMAT:
    DATE_LENGTH: 'int' = 10
    DATA_LENGTH: 'int' = 23
    SOURCE_CHUNK_DATE_TERM: 'int' = 32