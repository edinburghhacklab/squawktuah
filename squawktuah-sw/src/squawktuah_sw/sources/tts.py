import os
from functools import cached_property
from pathlib import Path
from tempfile import mkstemp
from typing import Literal, override

import soundfile as sf
from kitten_tts_cpp import KittenTTS
from pydantic import ConfigDict, Field, computed_field

from squawktuah_sw.sources import Source


class TTSSource(Source):
    model_config = ConfigDict(arbitrary_types_allowed=True)  # pyright: ignore[reportUnannotatedClassAttribute]

    type: Literal["tts"]

    model: str = Field(default="KittenML/kitten-tts-mini-0.8")

    @override
    async def write_to_file(self, payload: str) -> Path:
        file_handle, out_file = mkstemp(suffix=".wav")
        _ = self.tts.generate_to_file(
            payload,
            out_file,
            voice="Bruno",  # TODO: customisation
        )
        os.close(file_handle)
        return Path(out_file)

    @override
    async def done_with_playing(self, path: Path):
        path.unlink(missing_ok=True)

    @computed_field
    @cached_property
    def tts(self) -> KittenTTS:
        return KittenTTS(self.model)
