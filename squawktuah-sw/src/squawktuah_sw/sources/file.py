from pathlib import Path
from typing import override

from squawktuah_sw.sources import Source


class FileSource(Source):
    base_path: Path

    def __init__(self, base_path: Path):
        self.base_path = base_path.resolve().absolute()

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
