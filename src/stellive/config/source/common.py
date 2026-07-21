from enum import Enum

class Sources(Enum):
    DE441ASCII = 'DE441ASCII'
    DE441BIN = 'DE441BIN'
    DE440T = 'DE440T'
    VSOP87 = 'VSOP87'
    ELP82B = 'ELP82B'
    IERS_BULLETIN_C = 'IERS_BULLETIN_C'
    IERS_IAU1980 = 'IERS_IAU1980'
    IERS_IAU2000 = 'IERS_IAU2000'

class SettingIndex(Enum):
    URL = 'url'
    DOWNLOAD_SITE = 'downloadSite'
    PARSED_SITE = 'parsedSite'
    EXTENSION = 'extension'
    DELIMITER = 'delimiter'
    GROUP_DELIMITER = 'groupDelimiter'
    HEADER_INDICATOR = 'headerIndicator'