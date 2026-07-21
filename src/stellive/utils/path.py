from typing import (
    Callable,
    Optional,
    Union
)
from pathlib import Path
import sys
import os

from stellive.utils.exceptions import PlatformError

MODULE_NAME: 'str' = 'stellive'

def to_path(path: 'Union[str, Path]') -> 'Path':
    if isinstance(path, str): return Path(path)
    elif isinstance(path, Path): return path
    else: raise TypeError(f'path {path} must be str or pathlib.Path. but got {type(path)}')

def get_folder(path: 'Union[str, Path]', level: 'int' = 1) -> 'Path':
    path = to_path(path)
    while level > 0:
        path = path.parent
        level -= 1
    return path

def fileSelector(dirPath: 'Union[str, Path]', fileFilterFunc: 'Callable[[Union[str, Path]], bool]') -> 'list[Path]':
    dirPath = to_path(dirPath)
    if not (dirPath.is_dir() and dirPath.exists()):
        raise ValueError(f"Invalid directory path: {dirPath}")
    result: 'list[Path]' = []
    for file in dirPath.iterdir():
        if fileFilterFunc(file):
            result.append(file)
    return result

def _get_appdata_path() -> 'Path':
    mobile: 'bool' = False
    match sys.platform:
        # windows platform
        case 'win32':
            appGround: 'Path' = Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData' / "Local"))
        # macOS platform
        case 'darwin':
            appGround = Path.home() / 'Library' / 'Application Support'
        # Android platform
        case _ if sys.platform == 'android' or hasattr(sys, 'getandroidapilevel'):
            if 'PREFIX' in os.environ:
                appGround = Path(os.environ.get('XDG_CONFIG_HOME', Path.home()))
            else:
                fDirectory: 'Optional[str]' = os.environ.get('ANDROID_APP_PATH') or os.environ.get('FILES_DIR')
                appGround = Path(fDirectory) if fDirectory else Path('.')
            mobile = True
        # IOS platform
        case 'ios':
            appGround = Path.home() / 'Documents'
            mobile = True
        # Linux platform
        case 'linux':
            appGround = Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config'))
        # other platform
        case _:
            raise PlatformError('not supported platform for stellive.')
    
    finalPath: 'Path' = appGround if mobile else appGround / MODULE_NAME
    finalPath.mkdir(parents=True, exist_ok=True)
    
    return finalPath

MODULE_DATA_PATH: 'Path' = _get_appdata_path()