import asyncio
import logging
import traceback

import aiomqtt

from squawktuah_sw.allocator import ChannelAllocator, DestinationAllocator
from squawktuah_sw.config import Config
from squawktuah_sw.player import play_audio

# logging.basicConfig()
logging.basicConfig(level=logging.DEBUG)

logger = logging.getLogger(__name__)

WORKERS = 2  # We only have 2 audio channels


class AppState:
    config: Config
    channel_alloc: ChannelAllocator
    dest_alloc: DestinationAllocator

    def __init__(self):
        self.config = Config.load()
        self.channel_alloc = ChannelAllocator()
        self.dest_alloc = DestinationAllocator(self.config.destinations)

    async def process_message(self, client: aiomqtt.Client):
        async for message in client.messages:
            # TODO: catch exceptions
            try:
                components = message.topic.value.split("/")
                assert components[0] == "sound"
                assert len(components) in [2, 3]
                if len(components) == 3:
                    _, destinations, source = components
                else:
                    _, destinations = components
                    source = "root"
                payload = message.payload.decode("utf-8")

                path = await self.config.sources[source].write_to_file(payload)

                try:
                    channel, lock = self.channel_alloc.reserve()
                    dest_names = (
                        list(self.config.destinations.keys())
                        if destinations == "all"
                        else destinations.split(",")
                    )
                    dests = [self.config.destinations[name] for name in dest_names]
                    async with lock, self.dest_alloc.reserve_all(dest_names):
                        await play_audio(dests, channel, path)

                finally:
                    await self.config.sources[source].done_with_playing(path)
            except Exception as e:  # noqa: BLE001
                logger.error(
                    f"exception when processing message to {message.topic.value}: {e}"
                )
                traceback.print_exc()
                await client.publish("sound/debug/exception", str(e))

    async def main(self):
        logger.info("connecting...")

        for dest in self.config.destinations.values():
            dest.set_muted()

        async with aiomqtt.Client("mqtt.hacklab") as client:
            logger.info("connected")
            topics = [
                f"sound/{dest}/{source}" if source != "root" else f"sound/{dest}"
                for dest in (list(self.config.destinations.keys()) + ["all"])
                for source in self.config.sources
            ]
            logger.info(f"subscribing to topics: {topics}")

            # TODO: sound/kill
            # TODO: sound/time-out

            for topic in topics:
                _ = await client.subscribe(topic)
            async with asyncio.TaskGroup() as tg:
                logger.info("starting workers...")
                for _ in range(WORKERS):
                    _ = tg.create_task(self.process_message(client))
            logger.info("workers finished, disconnecting.")


def main():
    asyncio.run(AppState().main())
