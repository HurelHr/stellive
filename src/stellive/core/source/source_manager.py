from typing import (
    Union,
    Callable,
    Optional,
    TYPE_CHECKING
)
from requests import get
from requests.status_codes import codes
from pathlib import Path

from stellive.utils.path import to_path

if TYPE_CHECKING:
    from requests import Response

class WebFile:
    def __init__(self, name: str, url: str) -> None:
        self.name: 'str' = name
        self.url: 'str' = url

class WebDataManager:
    __slots__ = ('parser', 'files', 'dest')
    def __init__(self, parser: 'Optional[Callable[[], list[WebFile]]]' = None, dest: 'Union[str, Path, None]' = None) -> None:
        self.parser: 'Optional[Callable[[], list[WebFile]]]' = parser
        self.files: 'list[WebFile]' = []
        self.dest: 'Optional[Path]' = to_path(dest) if dest is not None else dest

    def load_parser(self, parser: Callable[[], list[WebFile]]) -> None:
        self.parser = parser
    def set_dest(self, dest: str) -> None:
        self.dest = to_path(dest)
    
    def get_files(self) -> None:
        if self.parser is None:
            raise ValueError("Parser not loaded.")
        self.files = self.parser()
    
    def fetch_files(self) -> None:
        # set files
        if not self.files:
            self.get_files()
        # set destination folder
        if self.dest is None:
            raise ValueError("Destination not set.")
        self.dest.mkdir(parents=True, exist_ok=True)
        # fetch files
        for file in self.files:
            webFile: 'Response' = get(file.url)
            if webFile.status_code == codes.ok:
                with open(self.dest / file.name, 'wb') as f:
                    f.write(webFile.content)
            else:
                continue