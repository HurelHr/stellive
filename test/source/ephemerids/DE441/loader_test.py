from decimal import Decimal

from stellive.core.source.ephemerids.DE441.common import PlanetName
from stellive.core.source.ephemerids.DE441.loader import DE441Term

from test.reporter import Reporter

TEST_TERM = DE441Term(PlanetName.EARTH_MOON_BARYCENTER, '-105200')
DATA_LENGTH = TEST_TERM._lineLength

def get_actual() -> 'list[int]':
    result: 'list[int]' = []
    with open(TEST_TERM._file.index_path(PlanetName.EARTH_MOON_BARYCENTER), 'r', encoding='utf-8') as f:
        for i, c in enumerate(f.read()):
            if c == '\n':
                result.append(i)
    return result
def get_actual_lines() -> 'list[str]':
    with open(TEST_TERM._file.index_path(PlanetName.EARTH_MOON_BARYCENTER), 'r', encoding='utf-8') as f:
        result = list(f.readlines())
    return result

def test() -> None:
    with Reporter('loader section test') as rept:
        rept.benchStart()
        actualPosition = get_actual()
        rept.benchEnd()
        print(actualPosition)
        for i, v in enumerate(actualPosition):
            rept.writeln(f'expect position: {i * DATA_LENGTH}, actual position: {v}')

def slice_test() -> None:
    with Reporter('slice test') as rept:
        totalresult = True
        with open(TEST_TERM._file.index_path(PlanetName.EARTH_MOON_BARYCENTER), 'r', encoding='utf-8') as f:
            for i, li in enumerate(get_actual_lines()):
                if '\n' in li:
                    li = li.replace('\n', '')
                begin = i * (DATA_LENGTH + 1)
                f.seek(begin)
                slicedLine: 'str' = f.read(DATA_LENGTH-1)
                cmpRst: 'bool' = li == slicedLine
                rept.writeln(f'line number: {i}')
                rept.writeln(f'\texpect:')
                rept.writeln(f'\t\t{slicedLine}')
                rept.writeln(f'\tactual:')
                rept.writeln(f'\t\t{li}')
                rept.writeln(f'\tcompare: {cmpRst}')
                if not cmpRst:
                    totalresult = False
        rept.writeln(f'total compare result: {totalresult}')
        
def loader_test() -> None:
    rept = Reporter('loader test')
    rept.benchStart()
    with open(TEST_TERM._file.index_path(PlanetName.EARTH_MOON_BARYCENTER), 'r', encoding='utf-8') as f:
        for li in f.readlines():
            sep = li.split('|')
            jrange = sep.pop(0)
            begin, end = jrange.split(',')
            if Decimal(begin) <= Decimal('-105200') <= Decimal(end):
                conventionalCoord: 'list[list[Decimal]]' = [[Decimal(c) for c in coord.split(',')] for coord in sep]
                break
        else:
            raise ValueError('invalid file')
    rept.benchEnd()
    rept.writeln(f'conventional finding: {rept.benchmark}')
    rept.benchStart()
    dt = DE441Term(PlanetName.EARTH_MOON_BARYCENTER, '-105200')
    rept.benchEnd()
    rept.writeln(f'loader finding: {rept.benchmark}')
    rept.benchmark = None
    rept.writeln('compare:')
    for ex, conv in zip(dt.coefficients, conventionalCoord):
        rept.writeln(f'\tcoordinate name: {ex.coefficientName}')
        rept.writeln(f'\t\tconventional: {conv}')
        rept.writeln(f'\t\tloader: {ex.coefficientList}')
        rept.writeln(f'\t\tcompare: {all(c == e for c, e in zip(conv, ex.coefficientList))}')