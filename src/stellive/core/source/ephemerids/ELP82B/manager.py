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
from stellive.config.source.source_paths import SourcePaths

if TYPE_CHECKING:
    from bs4.element import Tag
    from requests import Response

class ELP82BParser:
    @classmethod
    def get_page(cls) -> BeautifulSoup:
        url: 'str' = SourcePaths.ELP82B.url
        page: 'Response' = get(url)
        if page.status_code == codes.ok:
            return BeautifulSoup(page.content, 'html.parser')
        else:
            raise ValueError(f"Failed to fetch ELP82B data from {url}")
    @classmethod
    def get_WebFile_list(cls, page: 'BeautifulSoup') -> list['Tag']:
        table: Optional['Tag'] = page.find('table')
        if table is None:
            raise ValueError("Failed to find table in ELP82B page")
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
            files.append(WebFile(name=f'{href_attr}', url=f"{SourcePaths.ELP82B.url}{href_attr}"))
        return files
    @staticmethod
    def parse_ELP82B() -> 'list[WebFile]':
        page: 'BeautifulSoup' = ELP82BParser.get_page()
        tags: 'list[Tag]' = ELP82BParser.get_WebFile_list(page)
        return ELP82BParser.collect_files(tags)

ELP82B_Manager = WebDataManager(parser=ELP82BParser.parse_ELP82B, dest=SourcePaths.ELP82B.downloadSite)