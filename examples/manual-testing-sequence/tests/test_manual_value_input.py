from flojoy.manual_input import await_measurement
from flojoy_cloud import test_sequencer


def test_manual_value_input():
    """
    Ask the operator to enter a numeric measurement (e.g., supply voltage).
    The value is exported and checked against the min/max configured in the UI.
    """
    value = await_measurement(prompt="Enter measured supply voltage", unit="V")
    test_sequencer.export(value)
    assert test_sequencer.is_in_range(value)

