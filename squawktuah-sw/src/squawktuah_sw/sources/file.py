from pathlib import Path
from typing import Literal, override

from pydantic import DirectoryPath

from squawktuah_sw.sources import Source


class FileSource(Source):
    type: Literal["file"]

    base_path: DirectoryPath

    @override
    async def write_to_file(self, payload: str) -> list[Path]:
        return [
            self.base_path.joinpath(
                Path(self.base_path)
                .joinpath(Path(p))
                .resolve()
                .relative_to(self.base_path)
            ).absolute()
            for p in payload.split(",")
        ]

    @override
    async def done_with_playing(self, paths: list[Path]):
        pass
