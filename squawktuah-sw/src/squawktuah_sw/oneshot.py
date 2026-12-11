import asyncio
import logging
import sys

from squawktuah_sw.allocator import ChannelAllocator, DestinationAllocator
from squawktuah_sw.config import Config
from squawktuah_sw.player import play_audio

logger = logging.getLogger()
logging.basicConfig(level=logging.DEBUG)


async def _main():
    config = Config.load()

    if len(sys.argv) < 4:
        logger.info(f"Usage: {sys.argv[0]} <source> <payload> <destination>")
        return

    source = config.sources[sys.argv[1]]
    channel_allocator = ChannelAllocator()
    destination_allocator = DestinationAllocator(config.destinations)
    payload = sys.argv[2]
    destinations = sys.argv[3].split(",")

    logger.info(f"preparing with source: {source}")
    path = await source.write_to_file(payload)
    logger.info(f"source returned path: {path}")

    channel, lock = channel_allocator.reserve()
    async with destination_allocator.reserve_all(destinations) as d, lock:
        logger.info("playing")
        await play_audio(d.destinations, channel, path)

    logger.info("done")
    await source.done_with_playing(path)


def main():
    asyncio.run(_main())
