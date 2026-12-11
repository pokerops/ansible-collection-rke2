"""Tests for plugins/filter/argocd.py."""

import pytest
from ansible.errors import AnsibleFilterError

DEFAULT_INCLUDE = "{*.yml,*.yaml}"
# The include lists downstream clusters use to leave monitoring out
WPN_INCLUDE = "{reflector.yml,keel.yml,postgres-operator.yml,sealedsecrets.yml,strimzi.yml,velero.yml,hubble.yml}"


@pytest.fixture
def match(filters):
    return filters["argocd_directory_match"]


@pytest.mark.parametrize(
    ("include", "exclude", "expected"),
    [
        # no filtering, and the collection's default include
        ("", "", True),
        (DEFAULT_INCLUDE, "", True),
        # include lists that leave monitoring out
        (WPN_INCLUDE, "", False),
        ("{reflector.yml,keel.yml}", "", False),
        # exclusions, alone and next to the default include
        (DEFAULT_INCLUDE, "prometheus-crds.yml", False),
        (DEFAULT_INCLUDE, "{prometheus-crds.yml,alloy.yml,kube-state-metrics.yml}", False),
        (DEFAULT_INCLUDE, "prometheus-*", False),
        (DEFAULT_INCLUDE, "keel.yml", True),
        (DEFAULT_INCLUDE, "{keel.yml,velero.yml}", True),
        # exclude wins over include
        ("prometheus-crds.yml", "prometheus-crds.yml", False),
    ],
)
def test_monitoring_globs(match, include, exclude, expected):
    assert match("prometheus-crds.yml", include, exclude) is expected


@pytest.mark.parametrize(
    ("include", "exclude", "expected"),
    [
        (DEFAULT_INCLUDE, "", True),
        (WPN_INCLUDE, "", True),
        # leaving strimzi out, alone and next to the monitoring exclusion
        (DEFAULT_INCLUDE, "strimzi.yml", False),
        (DEFAULT_INCLUDE, "{prometheus-crds.yml,strimzi.yml}", False),
        ("{reflector.yml,keel.yml}", "", False),
    ],
)
def test_strimzi_globs(match, include, exclude, expected):
    assert match("strimzi.yml", include, exclude) is expected


@pytest.mark.parametrize(
    ("pattern", "path", "expected"),
    [
        ("*.yml", "a.yml", True),
        ("*.yml", "a.yaml", False),
        # no separators: * crosses directories, as in Argo CD
        ("*.yml", "sub/a.yml", True),
        ("**.yml", "sub/a.yml", True),
        ("?.yml", "a.yml", True),
        ("?.yml", "ab.yml", False),
        ("[ab].yml", "b.yml", True),
        ("[a-c].yml", "c.yml", True),
        ("[!ab].yml", "a.yml", False),
        ("[!ab].yml", "c.yml", True),
        ("{a,b*}.yml", "bcd.yml", True),
        ("{a,{b,c}d}.yml", "cd.yml", True),
        ("{a,{b,c}d}.yml", "c.yml", False),
        # the whole path has to match, not a part of it
        ("a.yml", "xa.yml", False),
        ("a", "a.yml", False),
        # regex metacharacters are literal
        ("a.yml", "aXyml", False),
        ("a+(b).yml", "a+(b).yml", True),
        (r"\*.yml", "*.yml", True),
        (r"\*.yml", "a.yml", False),
        # outside alternatives, , and } are literal
        ("a,b}.yml", "a,b}.yml", True),
    ],
)
def test_glob_syntax(match, pattern, path, expected):
    assert match(path, pattern) is expected


# gobwas reads these leniently, not as written; failing beats guessing what
# Argo CD deploys
UNREADABLE = ["{a,b", "[ab", "[]", "a\\", "[a\\", "{}", "{,a}", "{a,}", "{a,,b}", "[a-]"]


@pytest.mark.parametrize("pattern", UNREADABLE)
def test_unreadable_include_fails(match, pattern):
    with pytest.raises(AnsibleFilterError, match="can't read glob"):
        match("a", pattern)


@pytest.mark.parametrize("pattern", UNREADABLE)
def test_unreadable_exclude_fails(match, pattern):
    with pytest.raises(AnsibleFilterError, match="can't read glob"):
        match("a", "", pattern)
