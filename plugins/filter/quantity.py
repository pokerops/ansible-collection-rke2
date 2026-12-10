"""Filters for Kubernetes resource quantities."""

import re
from decimal import Decimal

from ansible.errors import AnsibleFilterError

DOCUMENTATION = r"""
name: quantity_bytes
short_description: The number a Kubernetes quantity stands for
description:
  - Returns the value of a Kubernetes resource quantity such as C(5Gi),
    C(500M) or C(1.5e9), so that sizes written with different suffixes can
    be compared.
  - Binary suffixes (C(Ki) to C(Ei)) are powers of 1024, decimal ones
    (C(k) to C(E), and C(m) for thousandths) powers of 1000, as the API
    server reads them. Ansible's C(human_to_bytes) reads C(G) as C(Gi) and
    rejects C(Gi).
  - Fails on anything the API server wouldn't accept as a quantity.
options:
  _input:
    description: The quantity.
    type: str
    required: true
"""

EXAMPLES = r"""
grow: "{{ rke2_logging_volume_size | pokerops.rke2.quantity_bytes > claim_size | pokerops.rke2.quantity_bytes }}"
"""

RETURN = r"""
_value:
  description: The quantity's value, rounded up to a whole number.
  type: int
"""

_SUFFIXES = {
    "": 1,
    "m": Decimal("0.001"),
    "k": 1000,
    "M": 1000**2,
    "G": 1000**3,
    "T": 1000**4,
    "P": 1000**5,
    "E": 1000**6,
    "Ki": 1024,
    "Mi": 1024**2,
    "Gi": 1024**3,
    "Ti": 1024**4,
    "Pi": 1024**5,
    "Ei": 1024**6,
}

_QUANTITY = re.compile(r"^([+-]?(?:\d+\.?\d*|\.\d+))(?:([eE][+-]?\d+)|([a-zA-Z]*))$")


def quantity_bytes(quantity):
    text = str(quantity).strip()
    match = _QUANTITY.match(text)
    if not match or (match.group(3) or "") not in _SUFFIXES:
        raise AnsibleFilterError(f"quantity_bytes: {quantity!r} is not a Kubernetes quantity")
    number, exponent, suffix = match.groups()
    value = Decimal(number + (exponent or "")) * _SUFFIXES[suffix or ""]
    return int(value.to_integral_value(rounding="ROUND_CEILING"))


class FilterModule:
    def filters(self):
        return {"quantity_bytes": quantity_bytes}
