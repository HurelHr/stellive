from typing import (
    Any,
    Callable,
    Type,
    TypeVar,
    dataclass_transform
)

T = TypeVar('T')

@dataclass_transform()
def configurate(providerFunc: 'Callable[[str], Any]') -> 'Callable[[Type[T]], Type[T]]':
    def constructor(cls: 'Type[T]') -> 'Type[T]':
        annotations = getattr(cls, '__annotations__', {})

        for k, t in annotations.items():
            try:
                setattr(cls, k, t(providerFunc(k)))
            except ValueError as e:
                raise ValueError(f'un available value: {providerFunc(k)} to convert type: {t.__name__} for {k}.\noriginal messege: {e}')
            except TypeError as e:
                value = providerFunc(k)
                raise TypeError(f'un available type: {type(value)} value: {value} to convert type: {t.__name__} for {k}.\noriginal messege: {e}')

        return cls
    return constructor