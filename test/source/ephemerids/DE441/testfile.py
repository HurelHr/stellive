from os.path import (
    join,
    dirname,
    exists
)
from os import makedirs
from random import randint
from typing import TYPE_CHECKING

from stellive.config.source.source_paths import SourcePaths
from stellive.core.source.ephemerids.DE441.common import PlanetName
from stellive.core.source.ephemerids.DE441.parser import _DE441ChunkSlicer
from test.reporter import Reporter

if TYPE_CHECKING:
    from stellive.core.source.ephemerids.DE441.parser import (
        _HeaderCoefficientData
    )

DEBUG_MODE: 'bool' = False

class ShortPlanetName:
    @staticmethod
    def name(pName: 'PlanetName') -> str:
        match pName:
            case PlanetName.MERCURY:
                return 'MER'
            case PlanetName.VENUS:
                return 'VEN'
            case PlanetName.EARTH_MOON_BARYCENTER:
                return 'EMB'
            case PlanetName.MARS:
                return 'MAR'
            case PlanetName.JUPITER:
                return 'JUP'
            case PlanetName.SATURN:
                return 'SAT'
            case PlanetName.URANUS:
                return 'URA'
            case PlanetName.NEPTUNE:
                return 'NEP'
            case PlanetName.PLUTO:
                return 'PLU'
            case PlanetName.MOON:
                return 'MOON'
            case PlanetName.SUN:
                return 'SUN'
            case PlanetName.EARTH_NUTATIONS:
                return 'NUT'
            case PlanetName.LUNAR_MANTLE_LIBRATION:
                return 'LML'
            case _:
                raise ValueError(f'invalid planet name {pName}')
def header_data(planet: 'PlanetName') -> '_HeaderCoefficientData':
    match planet:
        case PlanetName.MERCURY:
            return _DE441ChunkSlicer.MERCURY
        case PlanetName.VENUS:
            return _DE441ChunkSlicer.VENUS
        case PlanetName.EARTH_MOON_BARYCENTER:
            return _DE441ChunkSlicer.EARTH_MOON_BARYCENTER
        case PlanetName.MARS:
            return _DE441ChunkSlicer.MARS
        case PlanetName.JUPITER:
            return _DE441ChunkSlicer.JUPITER
        case PlanetName.SATURN:
            return _DE441ChunkSlicer.SATURN
        case PlanetName.URANUS:
            return _DE441ChunkSlicer.URANUS
        case PlanetName.NEPTUNE:
            return _DE441ChunkSlicer.NEPTUNE
        case PlanetName.PLUTO:
            return _DE441ChunkSlicer.PLUTO
        case PlanetName.MOON:
            return _DE441ChunkSlicer.MOON
        case PlanetName.SUN:
            return _DE441ChunkSlicer.SUN
        case PlanetName.EARTH_NUTATIONS:
            return _DE441ChunkSlicer.EARTH_NUTATIONS
        case PlanetName.LUNAR_MANTLE_LIBRATION:
            return _DE441ChunkSlicer.LUNAR_MANTLE_LIBRATION
        case _:
            raise ValueError(f'invalid planet name {planet}')

TEST_HOME: 'str' = dirname(__file__)

PSEUDO_DATA_NAME: 'str' = 'ascm00000.441'

JDAY_OFFSET: int = 32

class TestFileMaker:
    CHUNK_NAME_FORMAT: 'str' = ' {num:< 5}  1018'
    DATA_FORMAT: 'str' = '{sign}0.{digit:<016}D{signOver}{over:02}'
    CHUNK_DATA_SPACER: 'str' = '   '
    POSITIVE_SIGN: 'str' = ' '
    POSITIVE_OVER_SIGN: 'str' = '+'
    NEGATIVE_SIGN: 'str' = '-'
    @classmethod
    def get_jd_str(cls, jd: int) -> str:
        return cls.DATA_FORMAT.format(
            sign=cls.POSITIVE_SIGN if jd >= 0 else cls.NEGATIVE_SIGN,
            digit=abs(jd),
            signOver=cls.POSITIVE_OVER_SIGN,
            over=len(str(jd))
        )
    @classmethod
    def get_jd_range(cls, jd: int) -> list[str]:
        return [cls.get_jd_str(jd), cls.get_jd_str(jd + JDAY_OFFSET)]
    @classmethod
    def get_data_str(cls, data: str) -> str:
        if len(data) > 16: raise ValueError(f'too long data {data} input.')
        return cls.DATA_FORMAT.format(
            sign=cls.POSITIVE_SIGN if randint(0, 1) == 1 else cls.NEGATIVE_SIGN,
            digit=data,
            signOver=cls.NEGATIVE_SIGN if randint(0, 1) == 1 else cls.POSITIVE_OVER_SIGN,
            over=randint(0, 99)
        )
    @classmethod
    def data_builder(
        cls,
        planet: str,
        sub: int,
        coord: str,
        coefficientOrder: int,
        subroutineNum: int
    ) -> str:
        return f'{planet}-{sub}:{coord}{coefficientOrder:02}{subroutineNum:05}'
    @classmethod
    def planetCoordBuilder(cls, planet: PlanetName, group: int) -> list[str]:
        result: list[str] = []
        pName: str = ShortPlanetName.name(planet)
        header: '_HeaderCoefficientData' = header_data(planet)
        for sub in range(header.daysNum):
            for crd in header.coordinates:
                for cof in range(header.coefficientNumber):
                    result.append(
                        cls.data_builder(
                            planet = pName,
                            sub = sub+1,
                            coord = crd,
                            coefficientOrder = cof+1,
                            subroutineNum = group
                        )
                    )
        return result
    @classmethod
    def chunkDataBuilder(cls, group: int) -> list[str]:
        __rept = Reporter('TestFileMaker coefficient numbers', cls.chunkDataBuilder, desc='test chunk data builder. check quantity of coefficient same with header.441', silent=not DEBUG_MODE)
        __rept.benchStart()
        result: list[str] = []
        for pl in PlanetName:
            try:
                __rept.writeln(f'{pl}: {len(result) + 3}')
                result.extend(cls.planetCoordBuilder(pl, group))
            except ValueError as e:
                __rept.writeln(f'{pl}: {e}')
                continue
        __rept.benchEnd()
        return result
    @classmethod
    def chunkBuilder(cls, group: int) -> list[str]:
        result: list[str] = []
        result.extend(cls.get_jd_range(group*JDAY_OFFSET + 24000))
        for data in cls.chunkDataBuilder(group):
            result.append(cls.get_data_str(data))
        chunk = []
        chunk.append(cls.CHUNK_NAME_FORMAT.format(num=group))
        while result:
            lineData = []
            for i in range(3):
                try:
                    lineData.append(result.pop(0))
                except IndexError:
                    break
            chunk.append(cls.CHUNK_DATA_SPACER.join(lineData))
        return chunk
    @classmethod
    def make_file(cls) -> None:
        path = join(TEST_HOME, SourcePaths.ORIGINAL_SOURCE, PSEUDO_DATA_NAME)
        print(path)
        if not exists(dirname(path)):
            makedirs(dirname(path))
        with open(path, 'w', encoding='utf-8') as f:
            for i in range(100):
                chk = cls.chunkBuilder(i)
                f.write('\n'.join(chk))
                f.write('\n')