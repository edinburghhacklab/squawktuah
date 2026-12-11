import pytest

from squawktuah_sw.allocator import DestinationAllocator
from squawktuah_sw.config import AudioDestination


def allocator_for_test(n: int):
    return DestinationAllocator({str(i): AudioDestination() for i in range(n)})


@pytest.mark.asyncio
async def test_allocator_allocates_one():
    alloc = allocator_for_test(1)

    async with alloc.reserve_all(["0"]):
        assert True


@pytest.mark.asyncio
async def test_allocator_allocates_three():
    alloc = allocator_for_test(3)

    async with alloc.reserve_all(["0", "1", "2"]):
        assert True


@pytest.mark.asyncio
async def test_allocator_doesnt_double_allocate_single():
    alloc = allocator_for_test(1)

    async with alloc.reserve_all(["0"]):
        assert not alloc.is_available(["0"])


@pytest.mark.asyncio
async def test_allocator_doesnt_double_allocate_overlap():
    alloc = allocator_for_test(2)

    async with alloc.reserve_all(["0", "1"]):
        assert not alloc.is_available(["0"])


@pytest.mark.asyncio
async def test_allocator_allocates_nonoverlapping():
    alloc = allocator_for_test(2)

    async with alloc.reserve_all(["0"]), alloc.reserve_all(["1"]):
        assert True
