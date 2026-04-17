import asyncio
import time

from captain.internal.wsmanager import ConnectionManager
from captain.models.test_sequencer import MsgState, StatusTypes
from captain.routes.cloud import utcnow_str
from captain.types.test_sequence import TestSequenceMessage
from captain.types.worker import PoisonPill
from captain.utils.logger import logger

""" Acts as a bridge between backend components """


class WSManager:
    def __init__(self):
        self.ws = ConnectionManager()


# Manager for Test Sequencer activities
class TSManager(WSManager):
    def __init__(self):
        # holds the running sequencer (only one at a time)
        self.runner: asyncio.Runner | None = None
        self.pause = False
        self.poison_pill: PoisonPill | None = None
        self._manual_waiters: dict[str, asyncio.Future] = {}
        super().__init__()

    def new_runner(self, runner: asyncio.Runner):
        if self.runner is not None:
            self.kill_runner()
        self.runner = runner
        self.pause = False
        self.poison_pill = None

    def cleanup(self):
        self.runner = None
        self.pause = False
        self._manual_waiters.clear()

    async def wait_if_paused(self, id_of_test_waiting_for_resume: str):
        logger.info(f"Check if paused: {self.pause}")
        if self.pause:
            logger.info("Sending pause message")
            await self.ws.broadcast(
                TestSequenceMessage(
                    state=MsgState.paused.value,
                    target_id=id_of_test_waiting_for_resume,
                    status=StatusTypes.paused.value,
                    time_taken=-1,
                    created_at=utcnow_str(),
                    is_saved_to_cloud=False,
                    error=None,
                    value=None,
                )
            )
        while self.pause:
            logger.info("Waiting for pause to be lifted")
            if self.poison_pill is not None:
                logger.info("Poison pill detected")
                poison_pill = self.poison_pill
                self.poison_pill = None
                raise poison_pill
            time.sleep(0.5)

    def kill_runner(self):
        if self.runner is not None:
            logger.info("Killing TS Runner")
            try:
                self.poison_pill = PoisonPill()
                self.runner.close()
            except Exception:
                pass
            self.runner = None
            asyncio.run(
                self.ws.broadcast(
                    TestSequenceMessage(
                        MsgState.error.value,
                        "",
                        StatusTypes.aborted.value,
                        -1,
                        utcnow_str(),
                        False,
                        "Test sequence was interrupted",
                        None,
                    )
                )
            )

    def pause_runner(self):
        if self.runner is not None:
            logger.info("Pausing TS Runner")
            self.pause = True

    def resume_runner(self):
        if self.pause:
            logger.info("Resuming TS Runner")
            self.pause = False

    def set_manual_result(self, test_id: str, result: dict):
        fut = self._manual_waiters.get(test_id)
        if fut and not fut.done():
            fut.set_result(result)

    async def wait_for_manual_result(self, test_id: str) -> dict:
        fut = self._manual_waiters.get(test_id)
        if fut is None or fut.done():
            fut = asyncio.get_event_loop().create_future()
            self._manual_waiters[test_id] = fut
        return await fut
