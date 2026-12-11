from pathlib import Path
from typing import Literal, override

from pydantic import DirectoryPath

from squawktuah_sw.sources import Source


class FileSource(Source):
    type: Literal["file"]

    base_path: DirectoryPath

    @override
    async def write_to_file(self, payload: str) -> Path:
        return self.base_path.joinpath(
            Path(self.base_path)
            .joinpath(Path(payload))
            .resolve()
            .relative_to(self.base_path)
        ).absolute()

    @override
    async def done_with_playing(self, path: Path):
        pass
