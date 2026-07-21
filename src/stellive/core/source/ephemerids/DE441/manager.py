from typing import (
    Optional,
    TYPE_CHECKING
)
from bs4 import BeautifulSoup
from requests import get
from requests.status_codes import codes

from stellive.core.source.source_manager import (
    WebFile,
    WebDataManager
)
from stellive.config.source.source_paths import (
    SourcePaths,
)

if TYPE_CHECKING:
    from bs4.element import Tag
    from requests import Response

class DE441Parser:
    DE441_FORMAT: 'str' = '.441'
    @classmethod
    def get_page(cls) -> BeautifulSoup:
        url: 'str' = SourcePaths.DE441ASCII.url
        page: 'Response' = get(url)
        if page.status_code == codes.ok:
            return BeautifulSoup(page.content, 'html.parser')
        else:
            raise ValueError(f"Failed to fetch DE441 data from {url}")
    @classmethod
    def parse(cls, page: 'BeautifulSoup') -> list['Tag']:
        table: Optional['Tag'] = page.find('table')
        if table is None:
            raise ValueError("No table found in DE441 page")
        return table.find_all('tr')
    @classmethod
    def collect_files(cls, tags: list['Tag']) -> 'list[WebFile]':
        files: 'list[WebFile]' = []
        for tr in tags:
            if not cls.DE441_FORMAT in tr.text:
                continue
            link: Optional['Tag'] = tr.find('a')
            if link is None:
                continue
            href_attr = link.get('href')
            if href_attr is None:
                continue
            files.append(WebFile(name=f'{href_attr}', url=f"{SourcePaths.DE441ASCII.url}{href_attr}"))
        return files
    @staticmethod
    def parse_DE441() -> 'list[WebFile]':
        page: 'BeautifulSoup' = DE441Parser.get_page()
        tags: 'list[Tag]' = DE441Parser.parse(page)
        return DE441Parser.collect_files(tags)
    @staticmethod
    def parse_DE441BIN() -> 'list[WebFile]':
        fileName: 'str' = SourcePaths.DE441BIN.url.rsplit('/', 1).pop()
        return [WebFile(name=fileName, url=SourcePaths.DE441BIN.url)]

DE441_Manager = WebDataManager(parser=DE441Parser.parse_DE441, dest=SourcePaths.DE441ASCII.downloadSite)
DE441Bin_Manager = WebDataManager(parser=DE441Parser.parse_DE441BIN, dest=SourcePaths.DE441BIN.downloadSite)