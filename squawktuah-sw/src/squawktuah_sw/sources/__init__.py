from abc import ABC, abstractmethod
from pathlib import Path


class Source(ABC):
    @abstractmethod
    async def write_to_file(self, payload: str) -> Path:
        pass

    @abstractmethod
    async def done_with_playing(self, path: Path):
        pass
