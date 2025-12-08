Manual Testing Example (pytest)

This example shows how to use pytest tests with Flojoy Studio to:

- Export a fake sensor reading and check it against min/max set in the UI
- Prompt the operator to confirm LED behavior (manual pass/fail)
- Prompt the operator to enter a numeric measurement (manual value input)

Files

- tests/test_fake_sensor.py — simulates a sensor reading and range-checks via flojoy_cloud.test_sequencer
- tests/test_leds_on_off.py — uses manual Pass/Fail with optional comment via flojoy.manual_input
- tests/test_manual_value_input.py — uses manual numeric value entry via flojoy.manual_input.await_measurement

How to run in Flojoy Studio

1. In the Test Sequencer panel, import tests from this folder (Import Test → select examples/manual-testing-sequence/tests).
2. For numeric checks, configure min/max and unit in the UI for either test_fake_sensor.py or test_manual_value_input.py.
3. Run the sequence. When running test_leds_on_off.py, the app opens a Pass/Fail prompt (comment required on Fail). When running test_manual_value_input.py, the app opens a numeric input prompt.

Notes

- The runner provides the environment automatically. Tests should not set FLOJOY_TS_TEST_ID themselves.
- You can also use await_user_input() for pass/fail gating.
