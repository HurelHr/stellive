from decimal import Decimal
from pprint import pprint
from pathlib import Path

from stellive.core.source.ephemerids.DE441.parser import DE441Parser
from stellive.utils.path import fileSelector, get_folder
from stellive.config.source.source_paths import SourcePaths
from test.reporter import Reporter, TEST_HOME

def get_jd(s: 'Path'):
    print(f'file {s.name} now parsing')
    result = []
    group = None
    with open(s, 'r', encoding='utf-8') as f:
        for line in f.readlines():
            col = line.split()
            if len(col[0]) < 20 and group is None:
                group = col[0]
            elif len(col[0]) > 20 and group is not None:
                print(f'\tgroup: {group} is now parsing.')
                result.extend(col[:2])
                group = None
    return result

def execute():
    result = open(
        TEST_HOME / 'result.txt',
        'w',
        encoding='utf-8'
    )

    files = fileSelector(
        SourcePaths.DE441.local / SourcePaths.ORIGINAL_SOURCE,
        DE441Parser._data_file_filter
    )
    
    for f in files:
        for jd in get_jd(f):
            print(jd, file=result, sep='\n')

    result.close()
    
def analyze():
    result = {}
    with open(
        TEST_HOME / 'result.txt',
        'r',
        encoding='utf-8'
    ) as f:
        for jd in f.readlines():
            jd = jd.replace('D', 'E')
            djd = Decimal(jd)
            print(jd)
            sdjd = str(djd)
            spjd = sdjd.split('.')
            print(spjd)
            if spjd[1][0] in result:
                result[spjd[1][0]] += 1
            else:
                result[spjd[1][0]] = 1
    with open(
        TEST_HOME / 'analyze.txt',
        'w',
        encoding='utf-8'
    ) as f:
        pprint(result, stream=f)
        
def max_jd() -> None:
    maxLength: 'int' = 0
    with open(
        TEST_HOME / 'result.txt',
        'r',
        encoding='utf-8'
    ) as f:
        for jd in f.readlines():
            jd = jd.replace('D', 'E')
            djd = Decimal(jd)
            sjd = f'{djd:.1f}'
            if len(sjd) > maxLength:
                maxLength = len(sjd)
    print(maxLength)
    with Reporter('jul day length max', desc='maximum length of julian day data', recordSpawn=False) as r:
        print(f'maximum julian days length: {maxLength}', file=r)

