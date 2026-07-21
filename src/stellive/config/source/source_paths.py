from typing import (
    Callable,
    Union
)
from types import ModuleType
from pathlib import Path
import atexit
import json
import sys

from stellive.utils.path import MODULE_DATA_PATH
from stellive.config.source.common import (
    Sources,
    SettingIndex
)
from stellive.config.source.default import DefaultSetting
from stellive.config.config_base import configurate

class UserSetting:
    _userSetting: 'dict[str, dict[str, str]]' = {}
    _changed: 'bool' = False
    _initialized: 'bool' = False
    _settingFilePath: 'Path' = MODULE_DATA_PATH / 'config' / 'source_config.json'
    _defaultValues: 'DefaultSetting' = DefaultSetting()
    
    @classmethod
    def _initialize(cls) -> None:
        if not cls._settingFilePath.parent.exists():
            cls._settingFilePath.parent.mkdir(parents=True, exist_ok=True)
        if cls._initialized:
            return
        try:
            cls._userSetting = json.load(cls._settingFilePath.open('r', encoding='utf-8'))
        except FileNotFoundError as e:
            cls._userSetting = {}
        cls._initialized = True
    
    @classmethod
    def get(cls, data: 'Union[str, Sources]', attr: 'Union[str, SettingIndex]') -> 'str':
        if isinstance(attr, str):
            if attr in SettingIndex:
                attr = SettingIndex(attr)
            else:
                attr = SettingIndex[attr]
        cls._initialize()
        dSetting: 'dict[str, str]' = cls._userSetting.get(data if isinstance(data, str) else data.value, {})
        if attr in dSetting:
            return dSetting[attr.value]
        return cls._defaultValues.get(data, attr)
    @classmethod
    def set(cls, data: 'Sources', attr: 'SettingIndex', value: 'str', force: 'bool' = False) -> None:
        cls._initialize()
        dSetting: 'dict[str, str]' = cls._userSetting.get(data.value, {})
        if attr in dSetting and dSetting[attr.value] == value:
            return
        dSetting[attr.value] = value
        cls._changed = True
        if force:
            cls._save(json)
            cls._changed = False
    @classmethod
    def _save(cls, jsonModule: 'ModuleType'=json, opener: 'Callable'=open, builtinModule: 'ModuleType'=sys.modules['builtins']) -> None:
        if not cls._changed:
            return
        try:
            with opener(cls._settingFilePath, 'w', encoding='utf-8') as f:
                jsonModule.dump(cls._userSetting, f, indent=4, ensure_ascii=False)
        except Exception as e:
            raise Exception(f'failed store user setting to file: {e}')

atexit.register(UserSetting._save)

class SourcePaths:
    """Available Attributes:
    
        - url
        - downloadSite
        - parsedSite
        - extension
        - delimiter
        - groupDelimiter
        - headerIndicator
    """
    @configurate(lambda key: UserSetting.get(Sources.DE441ASCII, key))
    class DE441ASCII:
        url: str
        downloadSite: Path
        parsedSite: Path
        extension: str
        delimiter: str
        groupDelimiter: str
    @configurate(lambda key: UserSetting.get(Sources.DE441BIN, key))
    class DE441BIN:
        url: str
        downloadSite: Path
        parsedSite: Path
        extension: str
    @configurate(lambda key: UserSetting.get(Sources.DE440T, key))
    class DE440T:
        url: str
        downloadSite: Path
        parsedSite: Path
        extension: str
        delimiter: str
        groupDelimiter: str
    @configurate(lambda key: UserSetting.get(Sources.VSOP87, key))
    class VSOP87:
        url: str
        downloadSite: Path
        parsedSite: Path
        extension: str
        delimiter: str
        headerIndicator: str
    @configurate(lambda key: UserSetting.get(Sources.ELP82B, key))
    class ELP82B:
        url: str
        downloadSite: Path
        delimiter: str
    @configurate(lambda key: UserSetting.get(Sources.IERS_BULLETIN_C, key))
    class IERS_BULLETIN_C:
        url: str
        downloadSite: Path
        parsedSite: Path
        extension: str
        delimiter: str
    @configurate(lambda key: UserSetting.get(Sources.IERS_IAU1980, key))
    class IERS_IAU1980:
        url: str
        downloadSite: Path
        parsedSite: Path
        extension: str
        delimiter: str
        headerIndicator: str
    @configurate(lambda key: UserSetting.get(Sources.IERS_IAU2000, key))
    class IERS_IAU2000:
        url: str
        downloadSite: Path
        parsedSite: Path
        extension: str
        delimiter: str
        headerIndicator: str
