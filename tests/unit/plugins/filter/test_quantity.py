"""Tests for plugins/filter/quantity.py."""

import pytest
from ansible.errors import AnsibleFilterError


@pytest.fixture
def quantity_bytes(filters):
    return filters["quantity_bytes"]


@pytest.mark.parametrize(
    ("quantity", "expected"),
    [
        ("5Gi", 5 * 1024**3),
        ("512Mi", 512 * 1024**2),
        ("1Ti", 1024**4),
        ("1.5Gi", 3 * 1024**3 // 2),
        ("5G", 5 * 1000**3),
        ("500M", 500 * 1000**2),
        ("1k", 1000),
        ("5368709120", 5 * 1024**3),
        (5368709120, 5 * 1024**3),
        ("1.5e9", 1500000000),
        ("1E3", 1000),
        ("100m", 1),
        (" 5Gi ", 5 * 1024**3),
    ],
)
def test_reads_quantities(quantity_bytes, quantity, expected):
    assert quantity_bytes(quantity) == expected


def test_compares_across_suffixes(quantity_bytes):
    assert quantity_bytes("6Gi") > quantity_bytes("6G")
    assert quantity_bytes("5120Mi") == quantity_bytes("5Gi")


@pytest.mark.parametrize("quantity", ["", "Gi", "5GB", "5gi", "5 Gi", "five", "5Gi5"])
def test_rejects_non_quantities(quantity_bytes, quantity):
    with pytest.raises(AnsibleFilterError):
        quantity_bytes(quantity)
