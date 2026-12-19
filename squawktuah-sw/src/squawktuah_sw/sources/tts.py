import os
import wave
from functools import cached_property
from pathlib import Path
from tempfile import mkstemp
from typing import Literal, override

from piper_tts import PiperVoice
from pydantic import ConfigDict, Field, computed_field
from pydantic.types import FilePath

from squawktuah_sw.sources import Source


class TTSSource(Source):
    model_config = ConfigDict(arbitrary_types_allowed=True)  # pyright: ignore[reportUnannotatedClassAttribute]

    type: Literal["tts"]
    voice: FilePath

    @override
    async def write_to_file(self, payload: str) -> list[Path]:
        file_handle, out_file = mkstemp(suffix=".wav")
        with wave.open(str(out_file), "wb") as wav_file:
            _ = self.tts.synthesize_wav(payload, wav_file)
        os.close(file_handle)
        return [Path(out_file)]

    @override
    async def done_with_playing(self, paths: list[Path]):
        for path in paths:
            path.unlink(missing_ok=True)

    @computed_field
    @cached_property
    def tts(self) -> PiperVoice:
        return PiperVoice.load(self.voice)
