from enum import StrEnum
from functools import cached_property
from os import getenv
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field, model_validator

from squawktuah_sw.sources import Source
from squawktuah_sw.sources.file import FileSource


class AudioChannel(StrEnum):
    left = "L"
    right = "R"


class AudioDestination(BaseModel):
    sink: str
    channel: AudioChannel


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
