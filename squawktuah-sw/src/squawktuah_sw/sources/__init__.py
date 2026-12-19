from abc import ABC, abstractmethod
from pathlib import Path

from pydantic import BaseModel


class Source(BaseModel, ABC):  # pyright: ignore[reportUnsafeMultipleInheritance]
    @abstractmethod
    async def write_to_file(self, payload: str) -> list[Path]:
        pass

    @abstractmethod
    async def done_with_playing(self, paths: list[Path]):
        pass
