import logging
from asyncio import Lock
from types import TracebackType
from typing import Self

from pydantic import BaseModel, ConfigDict, Field

from squawktuah_sw.config import AudioChannel, AudioDestination

logger = logging.getLogger(__name__)


class DestinationSlot(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)  # pyright: ignore[reportUnannotatedClassAttribute]

    destination: AudioDestination
    lock: Lock = Field(default_factory=Lock)


class MultiLockHandle(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)  # pyright: ignore[reportUnannotatedClassAttribute]

    destinations: list[AudioDestination]
    locks: list[Lock]

    async def __aenter__(self) -> Self:
        logger.debug(f"attempting to hold {len(self.locks)} locks")
        for i, lock in enumerate(self.locks):
            logger.debug(f"enter lock {i}...")
            await lock.__aenter__()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
        /,
    ):
        for lock in self.locks:
            await lock.__aexit__(exc_type, exc_value, traceback)
        return self


class DestinationAllocator:
    destinations: dict[str, DestinationSlot]

    def __init__(self, destinations: dict[str, AudioDestination]):
        self.destinations = {
            name: DestinationSlot(destination=dest)
            for name, dest in destinations.items()
        }

    def reserve_all(self, names: list[str]) -> MultiLockHandle:
        logger.debug(f"request to reserve: {names}")
        slots: list[DestinationSlot] = []
        for name in names:
            slot = self.destinations.get(name, None)
            if slot is None:
                raise RuntimeError(f"Tried to reserve non-existent destination: {name}")
            slots.append(slot)

        return MultiLockHandle(
            destinations=[s.destination for s in slots],
            locks=[s.lock for s in slots],
        )

    def is_available(self, names: list[str]) -> bool:
        for name in names:
            slot = self.destinations.get(name, None)
            if slot is None:
                raise RuntimeError(
                    f"Tried to query availability of non-existent destination: {name}"
                )
            if slot.lock.locked():
                return False

        return True


class ChannelAllocator:
    left: Lock
    right: Lock

    def __init__(self):
        self.left = Lock()
        self.right = Lock()

    def reserve(self) -> tuple[AudioChannel, Lock]:
        if self.left.locked():
            return (AudioChannel.right, self.right)
        else:
            return (AudioChannel.left, self.left)

    def any_available(self) -> bool:
        return not (self.left.locked() and self.right.locked())
