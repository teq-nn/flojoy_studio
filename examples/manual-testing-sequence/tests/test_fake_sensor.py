from flojoy_cloud import test_sequencer
import random


def test_fake_sensor_readout():
    """
    Simulate a sensor reading and check it is within min/max
    configured in the Flojoy Test Sequencer UI for this step.
    """
    # Simulate a value near 3.3 V +/- 0.05 V
    value = 3.3 + (random.random() - 0.5) * 0.1
    test_sequencer.export(value)
    assert test_sequencer.is_in_range(value)

