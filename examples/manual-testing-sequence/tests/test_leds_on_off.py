from flojoy.manual_input import await_user_input


def test_leds_on_off():
    """
    Ask the operator to confirm LED behavior.

    The Flojoy UI will prompt: Were the LEDs ON then OFF in order?
    Pass if yes; include optional notes if not.
    """
    res = await_user_input(prompt="Were the LEDs ON then OFF in order?")
    assert res["pass"]

