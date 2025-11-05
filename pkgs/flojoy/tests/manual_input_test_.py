import os


def test_await_measurement_posts_correct_payload(monkeypatch):
    # Arrange
    os.environ["FLOJOY_TS_TEST_ID"] = "test-123"

    posted: dict = {}

    class DummyResp:
        status_code = 200

        def json(self):
            return {"value": 42.5}

    def fake_post(url, json, timeout=None):  # type: ignore
        posted["url"] = url
        posted["json"] = json
        posted["timeout"] = timeout
        return DummyResp()

    monkeypatch.setattr("flojoy.manual_input.requests.post", fake_post)

    from flojoy.manual_input import await_measurement

    # Act
    val = await_measurement(prompt="Enter value", unit="V")

    # Assert
    assert val == 42.5
    assert str(posted["url"]).endswith("/ts/manual/wait")
    body = posted["json"]
    assert body["testId"] == "test-123"
    assert body["prompt"] == "Enter value"
    assert body["unit"] == "V"
    assert body["mode"] == "value"

