from stellive.core.source.source_manager import (
    WebFile,
    WebDataManager
)
from stellive.config.source.source_paths import SourcePaths

class BulletinC:
    @staticmethod
    def parse_BulletinC() -> 'list[WebFile]':
        fileName: 'str' = SourcePaths.IERS_BULLETIN_C.url.rsplit('/', 1).pop()
        return [WebFile(name=fileName, url=SourcePaths.IERS_BULLETIN_C.url)]

IERS_BulletinC_Manager = WebDataManager(parser=BulletinC.parse_BulletinC, dest=SourcePaths.IERS_BULLETIN_C.downloadSite)