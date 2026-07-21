from typing import (
    Union,
    Optional,
    Generator,
    TYPE_CHECKING
)
from pathlib import Path

from stellive.core.source.ephemerids.DE441.common import (
    PlanetName,
    header_coordinate
)
from stellive.core.source.ephemerids.DE441.parser import DE441Parser
from stellive.config.source.source_paths import SourcePaths
from stellive.utils.path import (
    fileSelector,
    get_folder,
    MODULE_DATA_PATH
)

from test.source.ephemerids.DE441.testfile import ShortPlanetName
from test.reporter import Reporter

if TYPE_CHECKING:
    from stellive.core.source.ephemerids.DE441.parser import (
        _DE441SourceOpener,
        _DE441ParsedSource,
        _DE441ChunkSlicer,
        _DE441PlanetData
    )

TEST_HOME: 'Path' = MODULE_DATA_PATH / 'test' / 'source' / 'ephemerids' / 'DE441'
TEST_SOURCE_HOME: 'Path' = TEST_HOME / 'data'
# TEST_FILE_PATH: 'Path' =  / 'ascm00000.441'

class FilePreps:
    @classmethod
    def parsedFileGenerator(cls) -> 'Generator[_DE441SourceOpener, None, None]':
        return DE441Parser._parse_data_files(fileSelector(TEST_SOURCE_HOME, DE441Parser._data_file_filter))
    @classmethod
    def parsedSourceGenerator(cls) -> 'Generator[_DE441ParsedSource, None, None]':
        return DE441Parser._parsing_data(cls.parsedFileGenerator())
    @classmethod
    def get_sourceFile(cls) -> '_DE441ParsedSource':
        return next(cls.parsedSourceGenerator())
    @classmethod
    def get_chunk(cls, source: 'Optional[_DE441ParsedSource]' = None) -> '_DE441ChunkSlicer':
        if source is None:
            source = cls.get_sourceFile()
        return source.dataChunks[0]
    
class SlicingTest:
    @staticmethod
    def chunkTest(chunk: '_DE441ChunkSlicer') -> None:
        rept: 'Reporter' = Reporter(
            'de441 chunk slicer test',
            SlicingTest.chunkTest,
            desc='this is a test to check chunk slicer slice the de441 original data chunk properly.'
        )
        for pl, co in chunk.items():
            print(f'planet: {pl.value}', file=rept)
            for dt in co:
                print(f'\tdate: {dt.jdBegin} ~ {dt.jdEnd}', file=rept)
                for coord, dataList in zip(header_coordinate(pl), dt.coefficientData):
                    print(f'\t\tAll {coord} data in slice: {all(coord in dl for dl in dataList)}', file=rept)
                    print(f'\t\tAll {pl.value} data in slice: {all(ShortPlanetName.name(pl) in dl for dl in dataList)}', file=rept)
                    for coefficient in dataList:
                        print(f'\t\t\t{coefficient}', file=rept)
        rept.flush()
    @classmethod
    def _test_chunk(cls, chunk: '_DE441ChunkSlicer') -> 'bool':
        return all(cls._test_planet_data(co) for co in chunk.values())
    @staticmethod
    def _test_planet_data(planetData: 'list[_DE441PlanetData]') -> 'bool':
        return all(
            all(
                all(
                    all([coord in dl, ShortPlanetName.name(dt.planet) in dl]) for dl in dataList
                    ) for coord, dataList in zip(header_coordinate(dt.planet), dt.coefficientData)
                ) for dt in planetData
        )
    @classmethod
    def fileTest(cls, file: '_DE441ParsedSource') -> None:
        rept: 'Reporter' = Reporter(
            'de441 file test',
            SlicingTest.fileTest,
            desc='this is a test to check slicer can slice 100 of chunks without errors.'
        )
        for chunk in file.dataChunks:
            print(f'group number: {chunk.groupNumber}', file=rept)
            print(
                '\ttest result: ',
                'PASS' if cls._test_chunk(chunk)
                else 'FAIL',
                file=rept
            )
        rept.flush()

class FileMakingTest:
    @staticmethod
    def test() -> None:
        rept: 'Reporter' = Reporter(
            'de441 file making test',
            FileMakingTest.test,
            desc='this is a test to check de441 parser parse the file properly.'
        )
        rept.benchStart()
        file: '_DE441ParsedSource' = FilePreps.get_sourceFile()
        print(DE441Parser._get_file_name(file))
        print(f'stored file name: {DE441Parser._get_file_name(file)}', file=rept)
        try:
            DE441Parser._store_data(file)
        except Exception as e:
            rept.errorLog(e)
    @staticmethod
    def _get_pseudo_file() -> 'list[Path]':
        result: 'list[Path]' = []
        FILE: 'str' = '24000.0-27200.0.441'
        for content in TEST_HOME.iterdir():
            if content.is_dir():
                try:
                    pl = PlanetName(content)
                    result.append(content / FILE)
                except Exception as e:
                    continue
        return result
    @staticmethod
    def _chk_file(pName: 'str', path: 'Union[str, Path]') -> 'bool':
        with open(path, 'r', encoding='utf-8') as f:
            for line in f.readlines():
                if pName not in line:
                    return False
        return True
    @classmethod
    def _chk_all_coeff(cls, pName: 'str', path: 'Union[str, Path]', reporter: 'Reporter') -> None:
        testRst: 'str' = 'PASS'
        with open(path, 'r', encoding='utf-8') as f:
            for line in f.readlines():
                for k, v in cls._parse_line(line).items():
                    if k == 'JD':
                        reporter.writeln(f'-{"~".join(v)}')
                    else:
                        pNameTest: 'bool' = all(pName in c for c in v)
                        cNameTest: 'bool' = all(k in c for c in v)
                        reporter.writeln(f'\t- planet name {pName} contains: {"PASS" if pNameTest else "FAIL"}')
                        reporter.writeln(f'\t- coordination {k} contains: {"PASS" if cNameTest else "FAIL"}')
                        if not pNameTest or not cNameTest:
                            testRst = 'FAIL'
        reporter.writeln(f'<test summary: Planet {pName} has been {testRst}ED>\n')
    @classmethod
    def _parse_line(cls, line: 'str') -> 'dict[str, list[str]]':
        result: 'dict[str, list[str]]' = {}
        sects: 'list[str]' = line.split(SourcePaths.DE441ASCII.groupDelimiter)
        result['JD'] = sects.pop(0).split(SourcePaths.DE441ASCII.delimiter)
        for coeffLine in sects:
            coeffList: 'list[str]' = coeffLine.split(SourcePaths.DE441ASCII.delimiter)
            coord: 'str' = cls._get_coord_from_line(coeffList[0])
            result[coord] = coeffList
        return result
    @staticmethod
    def _get_coord_from_line(line: 'str') -> 'str':
        if ':' not in line:
            raise ValueError(f'invalid to parse coordinate from {line}')
        colon: 'int' = line.index(':')
        return line[colon + 1]
    @staticmethod
    def _get_short_planetname(pName: 'Path') -> 'str':
        pl: 'PlanetName' = PlanetName(pName.name)
        return ShortPlanetName.name(pl)
    @classmethod
    def validation(cls) -> None:
        rept: 'Reporter' = Reporter(
            'de441 file validation test',
            cls.validation,
            desc='this is a validation test of file making.'
        )
        for f in cls._get_pseudo_file():
            print(f'filename: {f.name} path: {f.absolute()}', file=rept)
            result: 'bool' = cls._chk_file(cls._get_short_planetname(get_folder(f, 2)), f.absolute())
            print(f'\ttest result: {"PASS" if result else "FAIL"}', file=rept)
    @classmethod
    def coefficient_validation(cls) -> None:
        rept: 'Reporter' = Reporter(
            'de441 file validation test: coefficient detail',
            cls.coefficient_validation,
            desc='this is a validation test of file making.\ntest a single coefficient contains pure data for given planet and coordination.'
        )
        for f in cls._get_pseudo_file():
            planet = get_folder(f, 2)
            rept.writeln(f'planet name: {planet}')
            rept.writeln(f'\t> filename: {f.name}')
            rept.writeln(f'\t> path: {f.absolute()}')
            rept.write_title('coefficient validation', fills = '—')
            cls._chk_all_coeff(cls._get_short_planetname(planet), f.absolute(), rept)