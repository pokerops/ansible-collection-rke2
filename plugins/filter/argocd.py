"""Filters reproducing Argo CD's behaviour for decisions made before it runs."""

import re

from ansible.errors import AnsibleFilterError

DOCUMENTATION = r"""
name: argocd_directory_match
short_description: Whether an Argo CD directory source deploys a file
description:
  - Returns whether a directory-type Argo CD source with the given
    C(directory.include) and C(directory.exclude) deploys the file at
    I(_input), a path relative to the source's C(path).
  - Matches the way Argo CD's repo server does (gobwas/glob v0.2.3, no
    separators, so C(*) also matches C(/)). C(*) and C(**) match any run of
    characters, C(?) any one character, C([abc]), C([a-z]) and C([!abc]) a
    character class, and C({a,b}) any of the alternatives, which may hold
    wildcards and nest. A backslash escapes the next character.
  - An empty pattern doesn't filter.
  - >-
    Fails on a pattern gobwas would read in a way this filter can't
    reproduce (unterminated braces, classes or escapes, empty classes or
    alternatives, a class range missing its end) rather than guess what
    Argo CD would deploy. Fix the pattern; Argo CD reads it leniently, not
    as intended.
  - >-
    One gobwas quirk is not reproduced, as no realistic file name hits it:
    a pattern that is only a prefix, C(*) and a suffix also matches a name
    shorter than prefix and suffix together (C(b*b) matches C(b)).
options:
  _input:
    description: File path relative to the source's C(path).
    type: str
    required: true
  include:
    description: The source's C(directory.include); empty includes every file.
    type: str
    default: ""
  exclude:
    description: The source's C(directory.exclude); empty excludes none.
    type: str
    default: ""
"""

EXAMPLES = r"""
_rke2_metrics_deploy: >-
  {{ 'prometheus-crds.yml' | pokerops.rke2.argocd_directory_match(
       rke2_argocd_apps_directory_include, rke2_argocd_apps_directory_exclude) }}
"""

RETURN = r"""
_value:
  description: True when the file passes the include pattern and not the exclude pattern.
  type: bool
"""


class GlobError(ValueError):
    """A pattern this filter can't read the way gobwas/glob does."""


def _class(pattern, start):
    """Translate the character class opening at pattern[start] ("[")."""
    i = start + 1
    negate = i < len(pattern) and pattern[i] == "!"
    if negate:
        i += 1
    parts = []
    while i < len(pattern) and pattern[i] != "]":
        char = pattern[i]
        if char == "\\":
            i += 1
            if i == len(pattern):
                raise GlobError("unterminated escape")
            char = pattern[i]
        if i + 1 < len(pattern) and pattern[i + 1] == "-":
            if i + 2 >= len(pattern) or pattern[i + 2] == "]":
                raise GlobError("character class range without an end")
            parts.append(f"{re.escape(char)}-{re.escape(pattern[i + 2])}")
            i += 3
        else:
            parts.append(re.escape(char))
            i += 1
    if i == len(pattern):
        raise GlobError("unterminated character class")
    if not parts:
        raise GlobError("empty character class")
    return ("[^" if negate else "[") + "".join(parts) + "]", i + 1


def _compile(pattern):
    regex, depth, i = [], 0, 0
    while i < len(pattern):
        char = pattern[i]
        if char == "\\":
            if i + 1 == len(pattern):
                raise GlobError("unterminated escape")
            regex.append(re.escape(pattern[i + 1]))
            i += 2
            continue
        if char == "*":
            regex.append(".*")
            while i + 1 < len(pattern) and pattern[i + 1] == "*":
                i += 1
        elif char == "?":
            regex.append(".")
        elif char == "[":
            translated, i = _class(pattern, i)
            regex.append(translated)
            continue
        elif char == "{":
            depth += 1
            regex.append("(?:")
        elif char in ",}" and depth:
            if regex[-1] in ("(?:", "|"):
                raise GlobError("empty alternative")
            if char == ",":
                regex.append("|")
            else:
                depth -= 1
                regex.append(")")
        else:
            regex.append(re.escape(char))
        i += 1
    if depth:
        raise GlobError("unterminated alternatives")
    return re.compile("".join(regex), re.DOTALL)


def _matches(pattern, path):
    try:
        compiled = _compile(pattern)
    except GlobError as error:
        raise AnsibleFilterError(f"argocd_directory_match: can't read glob {pattern!r}: {error}") from error
    return compiled.fullmatch(path) is not None


def argocd_directory_match(path, include="", exclude=""):
    path = str(path)
    if exclude and _matches(exclude, path):
        return False
    return not include or _matches(include, path)


class FilterModule:
    def filters(self):
        return {"argocd_directory_match": argocd_directory_match}
