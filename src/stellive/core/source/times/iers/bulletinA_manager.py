from stellive.core.source.source_manager import (
    WebFile,
    WebDataManager
)
from stellive.config.source.source_paths import SourcePaths

class IAU1980:
    @staticmethod
    def parse_IAU1980() -> 'list[WebFile]':
        fileName: 'str' = SourcePaths.IERS_IAU1980.url.rsplit('/', 1).pop()
        return [WebFile(name=fileName, url=SourcePaths.IERS_IAU1980.url)]
class IAU2000:
    @staticmethod
    def parse_IAU2000() -> 'list[WebFile]':
        fileName: 'str' = SourcePaths.IERS_IAU2000.url.rsplit('/', 1).pop()
        return [WebFile(name=fileName, url=SourcePaths.IERS_IAU2000.url)]


IERS_IAU1980_Manager = WebDataManager(parser=IAU1980.parse_IAU1980, dest=SourcePaths.IERS_IAU1980.downloadSite)
IERS_IAU2000_Manager = WebDataManager(parser=IAU2000.parse_IAU2000, dest=SourcePaths.IERS_IAU2000.downloadSite)