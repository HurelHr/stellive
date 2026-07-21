from typing import (
    Union,
    overload
)

from stellive.config.source.common import SettingIndex, Sources
from stellive.utils.exceptions import type_exception
from stellive.utils.path import MODULE_DATA_PATH

class _Searchables:
    def __class_getitem__(cls, key: 'Union[str, Sources]') -> 'str':
        if not isinstance(key, (str, Sources)): raise type_exception(cls.__name__, key, (str, Sources))
        finds = cls.__dict__.get(key if isinstance(key, str) else key.value, '')
        if isinstance(finds, str):
            return finds
        else:
            raise KeyError(f'invalid key{finds} to get values. use other key in stellive.config.source.common.Sources')
    def __getitem__(self, key: 'Union[str, Sources]') -> 'str':
        cls = self.__class__
        if not isinstance(key, (str, Sources)): raise type_exception(cls.__name__, key, (str, Sources))
        finds = cls.__dict__.get(key if isinstance(key, str) else key.value, '')
        if isinstance(finds, str):
            return finds
        else:
            raise KeyError(f'invalid key{finds} to get values. use other key in stellive.config.source.common.Sources')
    @classmethod
    def __contains__(cls, item: Union[str, Sources]) -> 'bool':
        if isinstance(item, Sources):
            item = item.value
        return item in cls.__annotations__
    @classmethod
    def get(cls, key: 'Union[str, Sources]') -> 'str':
        if isinstance(key, Sources):
            key = key.value
        finds = cls.__dict__.get(key, '')
        return finds

class URL(_Searchables):
    DE441ASCII: 'str' = "https://ssd.jpl.nasa.gov/ftp/eph/planets/ascii/de441/"
    DE441BIN: 'str' = "https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de441.bsp"
    DE440T: 'str' = "https://ssd.jpl.nasa.gov/ftp/eph/planets/ascii/de440t/"
    VSOP87: 'str' = "https://ftp.imcce.fr/pub/ephem/planets/vsop87/"
    ELP82B: 'str' = "https://ftp.imcce.fr/pub/ephem/moon/elp82b/"
    IERS_BULLETIN_C: 'str' = "https://maia.usno.navy.mil/ser7/tai-utc.dat"
    IERS_IAU1980: 'str' = "https://maia.usno.navy.mil/ser7/finals.all"
    IERS_IAU2000: 'str' = "https://maia.usno.navy.mil/ser7/finals2000A.all"

class DownloadSite(_Searchables):
    DE441ASCII: 'str' = str(MODULE_DATA_PATH / "web/jpl/de441/ascii")
    DE441BIN: 'str' = str(MODULE_DATA_PATH / "web/jpl/de441/bin")
    DE440T: 'str' = str(MODULE_DATA_PATH / "web/jpl/de440t")
    VSOP87: 'str' = str(MODULE_DATA_PATH / "web/imcce/vsop87")
    ELP82B: 'str' = str(MODULE_DATA_PATH / "web/imcce/elp82b")
    IERS_BULLETIN_C: 'str' = str(MODULE_DATA_PATH / "web/iers/bulletin_c")
    IERS_IAU1980: 'str' = str(MODULE_DATA_PATH / "web/iers/iau1980")
    IERS_IAU2000: 'str' = str(MODULE_DATA_PATH / "web/iers/iau2000")

class ParsedSite(_Searchables):
    DE441ASCII: 'str' = str(MODULE_DATA_PATH / "source/ephemerids/de441/ascii")
    DE441BIN: 'str' = str(MODULE_DATA_PATH / "source/ephemerids/de441/bin")
    DE440T: 'str' = str(MODULE_DATA_PATH / "source/times/tt_tdb")
    VSOP87: 'str' = str(MODULE_DATA_PATH / "source/ephemerids/vsop87")
    IERS_BULLETIN_C: 'str' = str(MODULE_DATA_PATH / "source/times/bulletin_c")
    IERS_IAU1980: 'str' = str(MODULE_DATA_PATH / "source/times/iau1980")
    IERS_IAU2000: 'str' = str(MODULE_DATA_PATH / "source/times/iau2000")

class ParsedExtension(_Searchables):
    DE441ASCII: 'str' = "441"
    DE441BIN: 'str' = "bsp"
    DE440T: 'str' = "440t"
    VSOP87: 'str' = "vsop"
    IERS_BULLETIN_C: 'str' = ""
    IERS_IAU1980: 'str' = ""
    IERS_IAU2000: 'str' = ""

class ContentDelimiter(_Searchables):
    DE441ASCII: 'str' = ","
    DE440T: 'str' = ","
    VSOP87: 'str' = ","
    ELP82B: 'str' = ","
    IERS_BULLETIN_C: 'str' = ","
    IERS_IAU1980: 'str' = ","
    IERS_IAU2000: 'str' = ","

class GroupDelimiter(_Searchables):
    DE441ASCII: 'str' = "|"
    DE440T: 'str' = "|"

class HeaderIndicator(_Searchables):
    VSOP87: 'str' = "#"
    IERS_BULLETIN_C: 'str' = ""
    IERS_IAU1980: 'str' = ""
    IERS_IAU2000: 'str' = ""

class DefaultSetting:
    defaultValues: 'dict[SettingIndex, _Searchables]' = {
        SettingIndex.URL: URL(),
        SettingIndex.DOWNLOAD_SITE: DownloadSite(),
        SettingIndex.PARSED_SITE: ParsedSite(),
        SettingIndex.EXTENSION: ParsedExtension(),
        SettingIndex.DELIMITER: ContentDelimiter(),
        SettingIndex.GROUP_DELIMITER: GroupDelimiter(),
        SettingIndex.HEADER_INDICATOR: HeaderIndicator()
    }
    @classmethod
    def get(cls, source: 'Union[str, Sources]', attribute: 'Union[str, SettingIndex]') -> 'str':
        if isinstance(attribute, str):
            attribute = SettingIndex(attribute) if attribute in SettingIndex else SettingIndex[attribute.upper()]
        return cls.defaultValues[attribute].get(source)
    @overload
    def __class_getitem__(cls, key: 'Union[str, slice[Union[str, Sources], Union[str, SettingIndex]]]') -> 'str': ...
    @overload
    def __class_getitem__(cls, key: 'SettingIndex') -> '_Searchables': ...
    def __class_getitem__(cls, key: 'Union[str, SettingIndex, slice[Union[str, Sources], Union[str, SettingIndex]]]') -> 'Union[str, _Searchables]':
        if isinstance(key, str):
            if '.' in key:
                opt1, opt2 = key.split('.')
                if opt1 in Sources and opt2 in SettingIndex:
                    settingValue = cls.defaultValues[SettingIndex[opt2]]
                    if opt1 in settingValue:
                        return settingValue[opt1]
                    else: raise KeyError(f'invalid key {opt1} not found in {settingValue}')
                elif opt1 in SettingIndex and opt2 in Sources:
                    settingValue = cls.defaultValues[SettingIndex[opt1]]
                    if opt2 in settingValue:
                        return settingValue[opt2]
                    else: raise KeyError(f'invalid key {opt2} not found in {settingValue}')
                else: raise KeyError(f'should both key: {opt1} and {opt2} should be in stellive.config.source.common.Source or SettingIndex')
            else: raise KeyError(f'not supported key. try Source.SettingIndex. both enumerous can found in stellive.config.source.common')
        elif isinstance(key, slice):
            source: 'Union[str, Sources]' = key.start
            attr: 'Union[str, SettingIndex]' = key.stop
            if isinstance(source, str):
                source = Sources[source]
            if isinstance(attr, str):
                attr = SettingIndex[attr]
            settingValue = cls.defaultValues[attr]
            if source in settingValue:
                return settingValue[source]
            else: raise KeyError(f'invalid key {source} not found in {settingValue}')
        elif isinstance(key, SettingIndex):
            return cls.defaultValues[key]
        else: raise TypeError(f'not supported type. expect str, SettingIndex or slice but got {type(key)}. it contains: {key}')
    @overload
    def __getitem__(self, key: 'Union[str, slice[Union[str, Sources], Union[str, SettingIndex], None]]') -> 'str': ...
    @overload
    def __getitem__(self, key: 'SettingIndex') -> '_Searchables': ...
    def __getitem__(self, key: 'Union[str, SettingIndex, slice[Union[str, Sources], Union[str, SettingIndex], None]]') -> 'Union[str, _Searchables]':
        cls = self.__class__
        if isinstance(key, str):
            if '.' in key:
                opt1, opt2 = key.split('.')
                if opt1 in Sources and opt2 in SettingIndex:
                    settingValue = cls.defaultValues[SettingIndex[opt2]]
                    if opt1 in settingValue:
                        return settingValue[opt1]
                    else: raise KeyError(f'invalid key {opt1} not found in {settingValue}')
                elif opt1 in SettingIndex and opt2 in Sources:
                    settingValue = cls.defaultValues[SettingIndex[opt1]]
                    if opt2 in settingValue:
                        return settingValue[opt2]
                    else: raise KeyError(f'invalid key {opt2} not found in {settingValue}')
                else: raise KeyError(f'should both key: {opt1} and {opt2} should be in stellive.config.source.common.Source or SettingIndex')
            else: raise KeyError(f'not supported key. try Source.SettingIndex. both enumerate can found in stellive.config.source.common')
        elif isinstance(key, slice):
            source: 'Union[str, Sources]' = key.start
            attr: 'Union[str, SettingIndex]' = key.stop
            if isinstance(source, str):
                source = Sources[source]
            if isinstance(attr, str):
                attr = SettingIndex[attr]
            settingValue = cls.defaultValues[attr]
            if source in settingValue:
                return settingValue[source]
            else: raise KeyError(f'invalid key {source} not found in {settingValue}')
        elif isinstance(key, SettingIndex):
            return cls.defaultValues[key]
        else: raise TypeError(f'not supported type. expect str, SettingIndex or slice but got {type(key)}. it contains: {key}')