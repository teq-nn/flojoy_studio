from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
import json
import pydantic
from captain.models.pytest.pytest_models import TestDiscoverContainer
from captain.models.test_sequencer import TestSequenceRun, MsgState, StatusTypes
from captain.utils.pytest.discover_tests import (
    discover_pytest_file,
    discover_robot_file,
)
from captain.utils.config import ts_manager
from captain.utils.test_sequencer.handle_data import handle_data
from captain.internal.manager import TSManager
from captain.utils.config import ts_manager
from captain.types.test_sequence import TestSequenceMessage
from captain.routes.cloud import utcnow_str
from captain.utils.logger import logger
from pydantic import BaseModel, Field
from threading import Thread
from typing import Literal

router = APIRouter(tags=["ws"])


@router.websocket("/ts-ws/{socket_id}")
async def websocket_endpoint(websocket: WebSocket, socket_id: str):
    if socket_id in list(ts_manager.ws.active_connections_map.keys()):
        logger.info(f"client {socket_id} is already connected!")
        return

    await ts_manager.ws.connect(websocket, socket_id=socket_id)
    logger.info(f"Accepted websocket {socket_id}")
    try:
        # await for messages and send messages (no need to read from frontend, this is used to keep connection alive)
        while True:
            data = await websocket.receive_text()
            data = json.loads(data)
            data = pydantic.TypeAdapter(TestSequenceRun).validate_python(data)
            Thread(target=handle_data, args=((data,))).start()

    except WebSocketDisconnect:
        await ts_manager.ws.disconnect(socket_id=socket_id)
        logger.info(f"Client {socket_id} is disconnected")


class DiscoverParams(BaseModel):
    path: str
    one_file: bool = Field(..., alias="oneFile")


@router.get("/discover/pytest/")
async def discover_pytest(params: DiscoverParams = Depends()):
    path = params.path
    one_file = params.one_file
    return_val, missing_lib, errors = [], [], []  # For passing info between threads
    thread = Thread(
        target=discover_pytest_file,
        args=(path, one_file, return_val, missing_lib, errors),
    )
    thread.start()
    thread.join()
    return TestDiscoverContainer(
        response=return_val,
        missing_libraries=missing_lib,
        error=errors[0] if len(errors) > 0 else None,
    )


@router.get("/discover/robot/")
async def discover_robot(params: DiscoverParams = Depends()):
    path = params.path
    one_file = params.one_file
    return_val, errors = [], []  # For passing info between threads
    thread = Thread(
        target=discover_robot_file,
        args=(path, one_file, return_val, errors),
    )
    thread.start()
    thread.join()
    return TestDiscoverContainer(
        response=return_val,
        missing_libraries=[],
        error=errors[0] if len(errors) > 0 else None,
    )


class ManualWaitBody(BaseModel):
    testId: str = Field(..., alias="testId")
    prompt: str | None = None
    unit: str | None = None
    mode: Literal["pass_fail", "value"] | None = None
    requireCommentOnFail: bool | None = None


@router.post("/ts/manual/wait")
async def manual_wait(body: ManualWaitBody):
    # Notify UI to open prompt for this test
    await ts_manager.ws.broadcast(
        TestSequenceMessage(
            state=MsgState.manual_input.value,
            target_id=body.testId,
            status=StatusTypes.running.value,
            time_taken=-1,
            created_at=utcnow_str(),
            is_saved_to_cloud=False,
            error=body.prompt,
            value=None,
            meta={
                "inputType": body.mode or ("value" if body.unit else "pass_fail"),
                "unit": body.unit,
                "requireCommentOnFail": bool(body.requireCommentOnFail)
                if body.requireCommentOnFail is not None
                else False,
            },
        )
    )
    # Wait for user input via WS event manual_result
    result = await ts_manager.wait_for_manual_result(body.testId)
    return result
