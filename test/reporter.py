from typing import (
    Any,
    Iterable,
    Callable,
    Optional,
    Union,
    TYPE_CHECKING
)
from time import (
    strftime,
    strptime,
    time,
    localtime
)
from os import getcwd
from traceback import format_exc
from inspect import ismodule
import sys
from pathlib import Path

from stellive.utils.path import MODULE_DATA_PATH

if TYPE_CHECKING:
    from time import struct_time
    from typing import TypeVar
    funcReturn = TypeVar('funcReturn')

__version__ = "1.0.0"

__all__ = [
    "Reporter", "auto_bench"
]

TEST_HOME: 'Path' = MODULE_DATA_PATH / 'test'
REPORT_HOME: 'Path' = TEST_HOME / 'reports'
INVALID_FILE_CHARS: 'list[str]' = ['<','>',':','"','/','\\','|','?','*']
def _normalize_title(title: 'str') -> 'str':
    for char in INVALID_FILE_CHARS:
        title = title.replace(char, '_')
    return title

class _Benchmark:
    _TIME_FORMAT: 'str' = '%Y.%m.%d %H:%M:%S'
    _STR_FORMAT: 'str' = 'Benchmark start: {startTime}, end: {endTime}. for {secondDur:.3f}s elapsed.'
    def __init__(self) -> None:
        self.begin: 'float' = time()
        self.end: 'Optional[float]' = None
    def terminate(self) -> None:
        if self.end is None:
            self.end = time()
    def restart(self) -> None:
        self.begin = time()
        self.end = None
    def __str__(self) -> 'str':
        end = self.end if self.end else time()
        return self._STR_FORMAT.format(
            startTime=strftime(self._TIME_FORMAT, localtime(self.begin)),
            endTime=strftime(self._TIME_FORMAT, localtime(end)),
            secondDur=self.duration() if self.end else self._calc_duration(end)
        )
    def __repr__(self) -> 'str':
        return f'<{self.__class__} object at {hex(id(self))}, {str(self)}>'
    def duration(self) -> 'float':
        end = self.end if self.end else time()
        return end - self.begin
    def _calc_duration(self, end: 'float') -> float:
        return end - self.begin
    @property
    def beginTime(self) -> 'struct_time':
        return localtime(self.begin)
    @property
    def endTime(self) -> 'struct_time':
        return localtime(self.end)
class Reporter:
    _TIME_FORMAT: 'str' = '%Y.%m.%d %H:%M:%S'
    _FILE_TIME_FORMAT: 'str' = '%Y%m%d_%H%M%S'
    _FILE_NAME_FORMAT: 'str' = 'report_{title}_{timestamp}.rept'
    _REPORT_FOLDER: 'str' = 'reports'
    _SEPARATOR_LENTH: 'int' = 80
    def __init__(
        self,
        title: 'str',
        whoCalled: 'Any' = None,
        recordSpawn: 'bool' = True,
        reportPath: 'Union[str, Path, None]' = None,
        desc: 'str' = '',
        silent: 'bool' = False
    ) -> None:
        self.title: 'str' = title
        self.desc: 'str' = desc
        self.called = whoCalled
        self.testModule =  whoCalled
        self.callLocation: 'str' = getcwd()
        self._buffer: 'list[str]' = []
        self.spawnTime: 'Optional[str]' = None
        self.benchmark: 'Optional[_Benchmark]' = None
        self.reportPath = reportPath        # type: ignore
        if recordSpawn:
            self.spawnTime = self._get_timestamp()
        
        self.silent: 'bool' = silent
    @property
    def called(self) -> 'str':
        return self._call
    @called.setter
    def called(self, value: 'Any') -> None:
        if isinstance(value, str):
            self._call = value
        else:
            self._call = repr(value)
    @property
    def testModule(self) -> 'str':
        return self._moduleName
    @testModule.setter
    def testModule(self, value: 'Any') -> None:
        self._moduleName = self._get_package_name(value)
    def append(self, value: 'Any') -> None:
        """
        add value to buffer.
        if non-str instance, use str() to convert
        """
        if isinstance(value, str):
            self._buffer.append(value)
        else:
            self._buffer.append(str(value))
    def extend(self, it: 'Iterable[Any]') -> None:
        """
        store member to buffer.
        if non-Iterable[str] object, store str(member) instead.
        """
        for value in it:
            self.append(value)
    def record(self, value: 'Any') -> None:
        """
        store repr of given value to buffer
        """
        self.append(repr(value))
    def writeln(self, S: 'str') -> None:
        """
        store string with newline to buffer
        """
        self.append(S + '\n')
    def write(self, S: 'str') -> 'int':
        """
        this method is a duct-type interface for pprint(stream=) and print(file=)
        store given str to buffer. without modification of given value.
        """
        if S:
            self.append(S)
        return len(S)
    def errorLog(self, e: 'Exception') -> None:
        self.writeln(self._title_decorator('EXCEPTION RAISED'))
        self.writeln(f'an error has been raised on: {self.called}')
        self.writeln(f'\t- Error type: {type(e).__name__}')
        self.writeln(f'\t- Error message: {e}')
        self.writeln(self._title_decorator('TRACEBACK', fills='≈'))
        self.writeln(format_exc())
        self.writeln(self._title_decorator())
    def write_title(self, title: 'str', fills: 'str' = '=', fillLenth: 'Optional[int]' = None) -> None:
        self.write(self._title_decorator(title, fills, fillLenth))
    @property
    def buffer(self) -> 'list[str]':
        return self._buffer
    @buffer.setter
    def buffer(self, value: 'Any') -> None:
        if isinstance(value, str):
            self.append(value)
        elif isinstance(value, Iterable):
            self.extend(value)
        else:
            self.record(value)
    @buffer.deleter
    def buffer(self) -> None:
        self.flush()
    @property
    def reportPath(self) -> 'Path':
        return self._reportPath
    @reportPath.setter
    def reportPath(self, value: 'Union[str, Path, None]') -> None:
        if value is None:
            self._reportPath: 'Path' = TEST_HOME
        elif isinstance(value, (str, Path)):
            self._reportPath = Path(value)
        else:
            raise TypeError(f"path should be string, bytes or os.PathLike, not {type(value)}")
    def flush(self) -> None:
        """
        store all buffer to file and clear buffer
        """
        if self.buffer:
            self._write_to_file()
        self.buffer.clear()
    def _get_file_path(self) -> 'Path':
        return self.reportPath / self._FILE_NAME_FORMAT.format(
                title = _normalize_title(self.title),
                timestamp = self._get_file_timestamp(self.spawnTime) if self.spawnTime else self._get_file_timestamp()
            )
    def _chk_append_mode(self, filePath: 'Path') -> 'bool':
        return filePath.exists() and filePath.is_file()
    @classmethod
    def _title_decorator(cls, title: 'str' = '', fills: 'str' = '=', titleLenth: 'Optional[int]' = None):
        return '{0:{fills}^{sep_len}}\n'.format(title, fills = fills, sep_len = titleLenth if titleLenth else cls._SEPARATOR_LENTH)
    def _write_to_file(self) -> None:
        if self.silent:
            return None
        filePath: 'Path' = self._get_file_path()
        filePath.mkdir(parents=True, exist_ok=True)
        appendMode = self._chk_append_mode(filePath)
        with open(
            file = filePath,
            mode = 'a' if appendMode else 'w',
            encoding='utf-8'
        ) as rept:
            if appendMode:
                rept.write('\n' + self._title_decorator('APPENDED REPORT'))
            else:
                rept.write(self._title_decorator('REPORT'))
                rept.write(self.title + '\n')
                if self.desc:
                    rept.write(f'\t- description: {self.desc}\n')
                rept.write(f'\t- called: {self.called}\n')
                if self.testModule:
                    rept.write(f'\t- test module: {self.testModule}\n')
                if self.callLocation:
                    rept.write(f'\t- call location: {self.callLocation}\n')
                if self.spawnTime:
                    rept.write(f'\t- spawn time: {self.spawnTime}\n')
            if self.benchmark:
                rept.write(self._title_decorator('BENCHMARK RESULT'))
                rept.write(str(self.benchmark) + '\n')
                rept.write('{0:=^{sep_len}}\n'.format('', sep_len = self._SEPARATOR_LENTH))
            rept.write(f'- notation time: {self._get_timestamp()}\n')
            rept.write(self._title_decorator('REPORT CONTENT'))
            for line in self.buffer:
                rept.write(line)
    def benchStart(self) -> None:
        self.benchmark = _Benchmark()
    def benchEnd(self) -> None:
        if self.benchmark:
            self.benchmark.terminate()
    @classmethod
    def _get_timestamp(cls) -> 'str':
        return strftime(cls._TIME_FORMAT, localtime())
    @classmethod
    def _get_file_timestamp(cls, value: 'Optional[str]' = None) -> 'str':
        if value:
            return strftime(cls._FILE_TIME_FORMAT, strptime(value, cls._TIME_FORMAT))
        return strftime(cls._FILE_TIME_FORMAT, localtime())
    @staticmethod
    def _get_package_name(o: 'object') -> 'str':
        if ismodule(o):
            name = o.__name__
        elif hasattr(o, '__module__'):
            name = o.__module__
        else:
            name = o.__class__.__module__
        if name == 'builtins':
            frame = sys._getframe(1)
            name = frame.f_globals.get('__name__', 'builtins')
        return name
    def __enter__(self) -> 'Reporter':
        self.benchStart()
        return self
    def __exit__(self, exc_type: 'Any', exc_value: 'Any', traceback: 'Any') -> None:
        self.benchEnd()
        self.flush()
    def __del__(self) -> None:
        if self.benchmark:
            self.benchEnd()
        self.flush()

def auto_bench(func: 'Callable[..., funcReturn]', *args, **kwargs) -> 'funcReturn':
    with Reporter(
        title = f'test {repr(func)}',
        whoCalled = func,
        desc = f'the benchmark test of {repr(func)} function.'
    ) as rept:
        try:
            rtn = func(*args, **kwargs)
            if rtn:
                rept.record(rtn)
            return rtn
        except Exception as e:
            rept.errorLog(e)
            raise e