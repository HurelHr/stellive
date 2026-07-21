from typing import Union
from pathlib import Path
from pprint import pprint

from stellive.core.source.ephemerids.DE441.common import PlanetName, ASCII_FORMAT
from stellive.config.source.source_paths import SourcePaths
from stellive.utils.path import fileSelector
from stellive.core.source.ephemerids.DE441.loader import DE441Term

from test.reporter import Reporter

def fit(f: 'Union[str, Path]') -> 'bool':
    if isinstance(f, str):
        f = Path(f)
    return f.suffix == '.441'

def files(p: 'PlanetName') -> 'list[Path]':
    return fileSelector(SourcePaths.DE441ASCII.downloadSite / p.value, fit)

def analyze() -> None:
    with Reporter('line validation test') as rept:
        for p in PlanetName:
            print(f'planet: {p.value}')
            result: 'dict[int, int]' = {}
            try:
                for f in files(p):
                    print(f'\tfile: {f.name}')
                    with open(f, 'r', encoding='utf-8') as s:
                        for l in s.readlines():
                            rowLen: 'int' = len(l)
                            if rowLen not in result:
                                result[rowLen] = 1
                            else:
                                result[rowLen] += 1
            except ValueError as e:
                rept.errorLog(e)
                continue
            rept.writeln(f'planet: {p.value}')
            pprint(result, stream=rept, indent=2)   # type: ignore
            rept.writeln('')
            
def line_expectation() -> None:
    with Reporter('line expectation') as rept:
        for p in PlanetName:
            print(f'planet: {p.value}')
            header = DE441Term._get_header(p)
            
            lineLength: 'int' = 2 * ASCII_FORMAT.DATE_LENGTH + 1 + 1\
                + ASCII_FORMAT.DATA_LENGTH * header.coefficient_number * len(header.coordinates)\
                + (header.coefficient_number - 1) * len(header.coordinates)\
                + (len(header.coordinates) - 1)\
                + 1
            rept.writeln(f'planet: {p.value}')
            rept.writeln(f'\texpected line length: {lineLength}')