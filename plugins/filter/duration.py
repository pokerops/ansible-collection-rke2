"""Filters for Go duration strings."""

import re
from decimal import Decimal

from ansible.errors import AnsibleFilterError

DOCUMENTATION = r"""
name: duration_seconds
short_description: The seconds a Go duration stands for
description:
  - Returns the length of a Go duration such as C(3m), C(1h30m) or
    C(1.5s), as Argo CD and other Go programs read their C(*_TIMEOUT)
    settings (C(time.ParseDuration)), so that a value set for one can derive
    another set in seconds.
  - Units are C(ns), C(us) (or C(µs)), C(ms), C(s), C(m) and C(h); each
    number needs one, except a bare C(0).
  - Fails on anything C(time.ParseDuration) wouldn't accept, and on
    negative durations.
options:
  _input:
    description: The duration.
    type: str
    required: true
"""

EXAMPLES = r"""
timeout_seconds: "{{ rke2_argocd_exec_timeout | pokerops.rke2.duration_seconds }}"
"""

RETURN = r"""
_value:
  description: The duration in seconds, rounded up to a whole number.
  type: int
"""

_UNITS = {
    "ns": Decimal("1e-9"),
    "us": Decimal("1e-6"),
    "µs": Decimal("1e-6"),  # U+00B5 micro sign
    "μs": Decimal("1e-6"),  # U+03BC Greek mu
    "ms": Decimal("1e-3"),
    "s": 1,
    "m": 60,
    "h": 3600,
}

_PART = re.compile(r"(\d+\.?\d*|\.\d+)([^\d.]+)")
_DURATION = re.compile(r"^\+?(?:(?:\d+\.?\d*|\.\d+)[^\d.]+)+$")


def duration_seconds(duration):
    text = str(duration).strip()
    if text in ("0", "+0"):
        return 0
    if not _DURATION.match(text):
        raise AnsibleFilterError(f"duration_seconds: {duration!r} is not a non-negative Go duration")
    total = Decimal(0)
    for number, unit in _PART.findall(text):
        if unit not in _UNITS:
            raise AnsibleFilterError(f"duration_seconds: {duration!r} has unknown unit {unit!r}")
        total += Decimal(number) * _UNITS[unit]
    return int(total.to_integral_value(rounding="ROUND_CEILING"))


class FilterModule:
    def filters(self):
        return {"duration_seconds": duration_seconds}
