import asyncio
import logging
from pathlib import Path
from shutil import which

from squawktuah_sw.allocator import AudioChannel
from squawktuah_sw.config import AudioDestination

logger = logging.getLogger(__name__)


async def play_audio(
    destinations: list[AudioDestination], channel: AudioChannel, filename: Path
):
    sox_path = which("sox_ng")
    assert sox_path is not None

    logger.info(
        f"playing {filename} to {channel} channel. destinations: {destinations}"
    )
    try:
        for dest in destinations:
            dest.set_from_channel(channel)

        cmd = [str(filename), "-d", "remix"]
        match channel:
            case AudioChannel.left:
                cmd += ["1,2", "0"]
            case AudioChannel.right:
                cmd += ["0", "1,2"]

        process = await asyncio.create_subprocess_exec(sox_path, *cmd)
        _ = await process.wait()
        assert process.returncode == 0  # pyright: ignore[reportUnknownMemberType]
    finally:
        for dest in destinations:
            dest.set_muted()
