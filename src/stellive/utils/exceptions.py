from typing import (
    Any,
    Union,
    TypeVar
)

TYPE_EXCEPTION_MSG: 'str' = 'Invalid type for {varName}. expect {types} but got {givenType}. value contains: {givenValue}'

def verval_concating(typeList: 'Union[list[Any], tuple[Any, ...]]', *, concatting: 'str' = 'or'):
    return f'{", ".join(getattr(o, "__name__", str(o))  for o in typeList[:-1])} {concatting} {getattr(typeList[-1], "__name__", str(typeList[-1]))}'
def _typeStr(classOrTypes: 'Union[type, TypeVar]') -> 'str':
    # TypeAlias
    if hasattr(classOrTypes, "__args__"):
        typeList = getattr(classOrTypes, "__args__")
        return verval_concating(typeList)
    # TypeVar
    elif hasattr(classOrTypes, "__constraints__"):
        typeList = getattr(classOrTypes, "__constraints__")
        return verval_concating(typeList)
    # list of types
    if isinstance(classOrTypes, (tuple, list)):
        return verval_concating(classOrTypes)
    # Exception
    elif isinstance(classOrTypes, Exception):
        return f'{classOrTypes}'
    # strings of type
    elif isinstance(classOrTypes, str):
        return classOrTypes
    else:
        return getattr(classOrTypes, "__name__", str(classOrTypes))

def type_exception(variable: 'str', given: 'object', expectTypes: 'Union[Any, type, TypeVar]') -> 'TypeError':
    return TypeError(
        TYPE_EXCEPTION_MSG.format(
            varName = variable,
            types = _typeStr(expectTypes),
            givenType=str(type(given)),
            givenValue=str(given)
        )
    )

VECTOR_NOT_IMPLEMENTED_MSG: 'str' = 'Vector {name} has no {kwname}. '

def vector_implemented_exception(vecName: 'str', kwName: 'str') -> 'Exception':
    return NotImplementedError(
        VECTOR_NOT_IMPLEMENTED_MSG.format(
            name = vecName,
            kwname = kwName
        )
    )

class PlatformError(Exception):
    pass