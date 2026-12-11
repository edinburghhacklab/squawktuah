import logging
from enum import StrEnum
from functools import cached_property
from os import getenv
from pathlib import Path
from typing import Any, Literal

from gpiozero.output_devices import DigitalOutputDevice
from pydantic import BaseModel, ConfigDict, Field, computed_field, model_validator

from squawktuah_sw.sources import Source
from squawktuah_sw.sources.file import FileSource

logger = logging.getLogger(__name__)


class GPIOConfig(BaseModel):
    pin: int | str
    active_high: bool

    def to_output_device(self, initial_value: bool = False) -> DigitalOutputDevice:
        return DigitalOutputDevice(
            pin=self.pin, active_high=self.active_high, initial_value=initial_value
        )


class AudioChannel(StrEnum):
    left = "L"
    right = "R"


class OnOffDevice:
    def __init__(self, output_device: DigitalOutputDevice | None):
        self.output = output_device

    def on(self):
        if self.output is not None:
            self.output.on()
        else:
            logger.debug("mock output toggled on")

    def off(self):
        if self.output is not None:
            self.output.off()
        else:
            logger.debug("mock output toggled off")


class AudioDestination(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)  # pyright: ignore[reportUnannotatedClassAttribute]

    mute_pin: GPIOConfig | None = None
    left_pin: GPIOConfig | None = None
    right_pin: GPIOConfig | None = None

    @computed_field
    @cached_property
    def mute(self) -> OnOffDevice:
        return OnOffDevice(
            self.mute_pin.to_output_device(True) if self.mute_pin is not None else None
        )

    @computed_field
    @cached_property
    def left(self) -> OnOffDevice:
        return OnOffDevice(
            self.left_pin.to_output_device(False) if self.left_pin is not None else None
        )

    @computed_field
    @cached_property
    def right(self) -> OnOffDevice:
        return OnOffDevice(
            self.right_pin.to_output_device(False)
            if self.right_pin is not None
            else None
        )

    def set_from_channel(self, channel: AudioChannel):
        match channel:
            case AudioChannel.left:
                logger.debug("setting to left channel and unmuting")
                self.left.on()
                self.right.off()
            case AudioChannel.right:
                logger.debug("setting to right channel and unmuting")
                self.right.on()
                self.left.off()
        self.mute.off()

    def set_muted(self):
        logger.debug("muting.")
        self.mute.on()
        self.left.off()
        self.right.off()


class SourceDesc(BaseModel):
    typ: Literal["file"] = Field(alias="type")
    extra_args: dict[str, Any]  # pyright: ignore[reportExplicitAny]


class Config(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)  # pyright: ignore[reportUnannotatedClassAttribute]

    destinations: dict[str, AudioDestination]
    source_descriptions: dict[str, SourceDesc]

    @staticmethod
    def load() -> "Config":
        load_path = getenv("SQUAWKTUAH_CONFIG", "./config.json")
        with Path(load_path).open("r") as f:
            return Config.model_validate_json(f.read())

    @computed_field
    @cached_property
    def sources(self) -> dict[str, Source]:
        return {k: create_source(desc) for k, desc in self.source_descriptions.items()}

    @model_validator(mode="after")
    def ensure_source_creation_works(self):
        self.sources  # noqa: B018

        return self


def create_source(desc: SourceDesc) -> Source:
    match desc.typ:
        case "file":
            base_path = desc.extra_args.get("base_path", None)
            assert isinstance(base_path, str)
            base_path = Path(base_path)
            assert base_path.is_dir()
            return FileSource(base_path=base_path)
