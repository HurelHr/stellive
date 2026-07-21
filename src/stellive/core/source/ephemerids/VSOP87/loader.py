from typing import (
    Any,
    Generator,
    overload,
    Union,
    TYPE_CHECKING
)
from pathlib import Path
from decimal import Decimal
import csv

from stellive.config.source.source_paths import SourcePaths
from stellive.core.source.ephemerids.VSOP87.common import (
    VSOP87VersionName,
    VSOP87BodyName,
    VSOP87VariableName
)
from stellive.core.source.ephemerids.VSOP87.common import FileSelector

if TYPE_CHECKING:
    from _collections_abc import (
        dict_items,
        dict_keys,
        dict_values
    )

class VSOP87Term:
    __slots__ = ('_alpha', '_rank', '_A', '_B', '_C')
    def __init__(
        self,
        alpha: 'Union[str, int, float, Decimal]',
        rank: 'Union[str, int, float, Decimal]',
        A: 'Union[str, int, float, Decimal]',
        B: 'Union[str, int, float, Decimal]',
        C: 'Union[str, int, float, Decimal]'
    ) -> None:
        self.alpha = alpha      # type: ignore
        self.rank = rank        # type: ignore
        self.A = A              # type: ignore
        self.B = B              # type: ignore
        self.C = C              # type: ignore
    @property
    def alpha(self) -> 'Decimal':
        return self._alpha
    @alpha.setter
    def alpha(self, value: 'Any') -> None:
        if isinstance(value, Decimal):
            self._alpha = value
        elif isinstance(value, (str, int, float)):
            self._alpha = Decimal(str(value))
        else:
            raise ValueError(f'Not supported value for attribute alpha. expect 1 Decimal, str, int or float value, got {type(value)} of {value}')
    @property
    def rank(self) -> 'Decimal':
        return self._rank
    @rank.setter
    def rank(self, value: 'Any') -> None:
        if isinstance(value, Decimal):
            self._rank = value
        elif isinstance(value, (str, int, float)):
            self._rank = Decimal(str(value))
        else:
            raise ValueError(f'Not supported value for attribute rank. expect 1 Decimal, str, int or float value, got {type(value)} of {value}')
    @property
    def A(self) -> 'Decimal':
        return self._A
    @A.setter
    def A(self, value: 'Any') -> None:
        if isinstance(value, Decimal):
            self._A = value
        elif isinstance(value, (str, int, float)):
            self._A = Decimal(str(value))
        else:
            raise ValueError(f'Not supported value for attribute A. expect 1 Decimal, str, int or float value, got {type(value)} of {value}')
    @property
    def B(self) -> 'Decimal':
        return self._B
    @B.setter
    def B(self, value: 'Any') -> None:
        if isinstance(value, Decimal):
            self._B = value
        elif isinstance(value, (str, int, float)):
            self._B = Decimal(str(value))
        else:
            raise ValueError(f'Not supported value for attribute B. expect 1 Decimal, str, int or float value, got {type(value)} of {value}')
    @property
    def C(self) -> 'Decimal':
        return self._C
    @C.setter
    def C(self, value: 'Any') -> None:
        if isinstance(value, Decimal):
            self._C = value
        elif isinstance(value, (str, int, float)):
            self._C = Decimal(str(value))
        else:
            raise ValueError(f'Not supported value for attribute C. expect 1 Decimal, str, int or float value, got {type(value)} of {value}')

class VSOP87DataLoader:
    __slots__ = ('_filePath', 'terms', 'sortedTerms', '_cur')
    @overload
    def __init__(
        self,
        path: 'str',
    ) -> None: ...
    @overload
    def __init__(
        self,
        version: 'VSOP87VersionName',
        body: 'VSOP87BodyName',
        variable: 'VSOP87VariableName'
    ) -> None: ...
    def __init__(self, *args, **kwargs) -> None:
            argNums = len(args) + len(kwargs)
            if argNums == 1:
                arg = args[0] if args else None
                arg = kwargs.get('path', arg)
                if isinstance(arg, (str, Path)):
                    self._from_path(arg)
                else:
                    raise ValueError(f"Invalid argument type: expect 1 str, got {type(arg)} in {args}, {kwargs}")
            elif argNums == 3:
                version = args[0] if args else None
                body = args[1] if len(args) >= 2 else None
                variable = args[2] if len(args) >= 3 else None
                version = kwargs.get('version', version)
                body = kwargs.get('body', body)
                variable = kwargs.get('variable', variable)
                if isinstance(version, VSOP87VersionName) and\
                    isinstance(body, VSOP87BodyName) and\
                    isinstance(variable, VSOP87VariableName):
                    self._from_selectors(version, body, variable)
                else:
                    raise ValueError(f"Invalid argument type: expect 3 arguments: VSOP87VersionName, BodyName, VariableName, got {type(version)}, {type(body)}, {type(variable)} in {args}, {kwargs}")
            else:
                raise ValueError(f"Invalid arguments: {args}, {kwargs}")
            self.terms: 'list[VSOP87Term]' = []
            self.load()
            self._organize()
            self._cur: int = 0

    def _from_path(self, path: 'Union[str, Path]') -> None:
        self.filePath = path        # type: ignore
    def _from_selectors(
        self,
        version: 'VSOP87VersionName',
        body: 'VSOP87BodyName',
        variable: 'VSOP87VariableName'
    ) -> None:
        self.filePath = FileSelector.get_path(version, body, variable)
    def _parse(self) -> 'Generator[list[str], None, None]':
        with open(self.filePath, 'r', encoding='utf-8') as f:
            reader = csv.reader(f, delimiter=SourcePaths.VSOP87.delimiter)
            for line in reader:
                if line[0].startswith(SourcePaths.VSOP87.headerIndicator):
                    continue
                yield line

    def load(self) -> None:
        for terms in self._parse():
            self.terms.append(VSOP87Term(*terms))
    def _organize(self) -> None:
        self.sortedTerms: 'dict[Decimal, list[VSOP87Term]]' = {}
        for term in self.terms:
            if term.alpha not in self.sortedTerms:
                self.sortedTerms[term.alpha] = []
            self.sortedTerms[term.alpha].append(term)

    @property
    def filePath(self) -> 'Path':
        return self._filePath
    @filePath.setter
    def filePath(self, value: 'Union[str, Path]') -> None:
        if isinstance(value, str):
            self._filePath = Path(value)
        elif isinstance(value, Path):
            self._filePath = value
        else:
            raise ValueError(f"Attribute path only accept str, got {type(value)}")

    def __iter__(self) -> 'Generator[VSOP87Term]':
        yield from self.terms
    def __len__(self) -> 'int':
        return len(self.terms)
    def __getitem__(self, key: 'Union[int, slice, Decimal, str, float]'):
        if isinstance(key, int):
            if key < 0 or key >= len(self.terms):
                raise IndexError(f"Index out of range: {key}")
            return self.terms[key]
        elif isinstance(key, slice):
            return self.terms[key]
        elif isinstance(key, (Decimal, str)):
            key = Decimal(key)
        elif isinstance(key, float):
            key = Decimal(str(key)).to_integral_value(rounding='ROUND_FLOOR')
        else:
            raise ValueError(f"Invalid key type: {type(key)}")
        return self.sortedTerms[key]
    def __setitem__(self, key: 'Any', value: 'Any'):
        raise SyntaxError("VSOP87Data is immutable")
    def items(self) -> 'dict_items[Decimal, list[VSOP87Term]]':
        """
        returns a key-value pair
        key repersents power of T(: alpha)
        value represents list of VSOP87Term(: with same power of T)
        """
        return self.sortedTerms.items()
    def keys(self) -> 'dict_keys[Decimal, list[VSOP87Term]]':
        return self.sortedTerms.keys()
    def values(self) -> 'dict_values[Decimal, list[VSOP87Term]]':
        return self.sortedTerms.values()
    def seek(self, value: int) -> None:
        if value < 0 or value > len(self.terms):
            raise IndexError(f"Index out of range: {value}")
        self._cur = value