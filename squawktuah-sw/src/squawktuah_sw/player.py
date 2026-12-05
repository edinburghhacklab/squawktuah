import asyncio
from pathlib import Path
from shutil import which

from squawktuah_sw.config import AudioChannel, AudioDestination


async def play_audio(destinations: list[AudioDestination], filename: Path):
    sox_path = which("sox_ng")
    assert sox_path is not None

    processes = []
    async with asyncio.TaskGroup() as tg:
        for dest in destinations:
            cmd = [str(filename), "-t", "pulseaudio", dest.sink, "remix"]
            match dest.channel:
                case AudioChannel.left:
                    cmd += ["1,2", "0"]
                case AudioChannel.right:
                    cmd += ["0", "1,2"]

            process = await asyncio.create_subprocess_exec(sox_path, *cmd)
            processes.append(process)  # pyright: ignore[reportUnknownMemberType]
            tg.create_task(process.wait())  # pyright: ignore[reportUnusedCallResult]

    for process in processes:  # pyright: ignore[reportUnknownVariableType]
        assert process.result().returncode == 0  # pyright: ignore[reportUnknownMemberType]
