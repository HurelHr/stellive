from typing import (
    Optional,
    Union,
    TYPE_CHECKING
)
from pathlib import Path
from bs4 import BeautifulSoup
from requests import get
from requests.status_codes import codes
from os.path import join

from stellive.core.source.source_manager import (
    WebFile,
    WebDataManager
)
from stellive.config.source.source_paths import SourcePaths
from stellive.core.source.ephemerids.VSOP87.common import (
    VSOP87VersionName,
    VSOP87BodyName,
    VSOP87VariableName
)

if TYPE_CHECKING:
    from bs4.element import Tag
    from requests import Response

class VSOP87WebParser:
    @classmethod
    def get_page(cls) -> BeautifulSoup:
        url: 'str' = SourcePaths.VSOP87.url
        page: 'Response' = get(url)
        if page.status_code == codes.ok:
            return BeautifulSoup(page.content, 'html.parser')
        else:
            raise ValueError(f"Failed to fetch VSOP87 data from {url}")
    @classmethod
    def get_WebFile_list(cls, page: 'BeautifulSoup') -> list['Tag']:
        table: Optional['Tag'] = page.find('table')
        if table is None:
            raise ValueError("Failed to find table in home page")
        return table.find_all('tr')
    @classmethod
    def collect_files(cls, tags: list['Tag']) -> 'list[WebFile]':
        files: 'list[WebFile]' = []
        for tr in tags:
            if 'Parent Directory' in tr.text:
                continue
            tds = tr.find_all('td')
            if len(tds) < 2:
                continue
            link = tds[1]
            href: Optional['Tag'] = link.find('a')
            if href is None:
                continue
            href_attr = href.get('href')
            if href_attr is None:
                continue
            files.append(WebFile(name=f'{href_attr}', url=f"{SourcePaths.VSOP87.url}{href_attr}"))
        return files
    @staticmethod
    def parse_VSOP87() -> 'list[WebFile]':
        page: 'BeautifulSoup' = VSOP87WebParser.get_page()
        tags: 'list[Tag]' = VSOP87WebParser.get_WebFile_list(page)
        return VSOP87WebParser.collect_files(tags)

VSOP87_Manager = WebDataManager(parser=VSOP87WebParser.parse_VSOP87, dest=SourcePaths.VSOP87.downloadSite)