"""Tests for plugins/filter/duration.py."""

import pytest
from ansible.errors import AnsibleFilterError


@pytest.fixture
def duration_seconds(filters):
    return filters["duration_seconds"]


@pytest.mark.parametrize(
    ("duration", "expected"),
    [
        ("3m", 180),
        ("90s", 90),
        ("1h30m", 5400),
        ("1h0m30s", 3630),
        ("2h", 7200),
        ("1.5m", 90),
        (".5h", 1800),
        ("1500ms", 2),
        ("100us", 1),
        ("100µs", 1),
        ("1ns", 1),
        ("0", 0),
        ("0s", 0),
        ("+3m", 180),
        (" 3m ", 180),
    ],
)
def test_reads_durations(duration_seconds, duration, expected):
    assert duration_seconds(duration) == expected


@pytest.mark.parametrize("duration", ["", "3", "180", "m", "3 m", "3M", "3min", "3d", "-3m", "1..5s", "3m-1s", 180])
def test_rejects_non_durations(duration_seconds, duration):
    with pytest.raises(AnsibleFilterError):
        duration_seconds(duration)
