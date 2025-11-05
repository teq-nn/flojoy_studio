from __future__ import annotations

import os
import time
from typing import Any, Dict, Optional

import requests


class ManualInputError(Exception):
    pass


def _backend_url() -> str:
    url = os.environ.get("FLOJOY_BACKEND_URL")
    if url:
        return url.rstrip("/")
    host = os.environ.get("FLOJOY_BACKEND_HOST", "127.0.0.1")
    port = os.environ.get("FLOJOY_BACKEND_PORT", "5392")
    return f"http://{host}:{port}"


def await_user_input(
    prompt: Optional[str] = None,
    unit: Optional[str] = None,
    timeout: Optional[float] = None,
    require_comment_on_fail: bool = True,
) -> Dict[str, Any]:
    """
    Block until the user submits manual input in Flojoy Studio.

    Returns a dict: {"pass": bool, "value": Optional[float], "unit": Optional[str], "error": Optional[str]}
    Raises ManualInputError if test id is missing or on HTTP error.
    """
    test_id = os.environ.get("FLOJOY_TS_TEST_ID")
    if not test_id:
        raise ManualInputError("FLOJOY_TS_TEST_ID is not set")

    url = _backend_url() + "/ts/manual/wait"
    try:
        resp = requests.post(
            url,
            json={
                "testId": test_id,
                "prompt": prompt,
                "unit": unit,
                "mode": "pass_fail",
                "requireCommentOnFail": require_comment_on_fail,
            },
            timeout=None if timeout is None else timeout,
        )
    except Exception as e:
        raise ManualInputError(f"Failed contacting backend: {e}")
    if resp.status_code != 200:
        raise ManualInputError(f"Backend returned {resp.status_code}: {resp.text}")
    data = resp.json()
    # Normalize keys
    return {
        "pass": bool(data.get("pass", False)),
        "value": data.get("value"),
        "unit": data.get("unit"),
        "error": data.get("error"),
    }


def await_measurement(
    prompt: Optional[str] = None,
    unit: Optional[str] = None,
    timeout: Optional[float] = None,
) -> Optional[float]:
    """
    Convenience wrapper that waits for a numeric value; returns the value or None.
    """
    # Directly call the backend indicating a value is expected
    test_id = os.environ.get("FLOJOY_TS_TEST_ID")
    if not test_id:
        raise ManualInputError("FLOJOY_TS_TEST_ID is not set")
    url = _backend_url() + "/ts/manual/wait"
    try:
        resp = requests.post(
            url,
            json={
                "testId": test_id,
                "prompt": prompt,
                "unit": unit,
                "mode": "value",
            },
            timeout=None if timeout is None else timeout,
        )
    except Exception as e:
        raise ManualInputError(f"Failed contacting backend: {e}")
    if resp.status_code != 200:
        raise ManualInputError(f"Backend returned {resp.status_code}: {resp.text}")
    res = resp.json()
    return res.get("value")
