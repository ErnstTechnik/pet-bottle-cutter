# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Parameter file (TOML) with named sections and clear errors.

    p = load("parameters.toml")
    p.spacer.diameter         # a missing key raises ParameterError('missing parameter spacer.diameter ...'), never a bare KeyError

Every driving dimension is written once, in the file, with its unit in a comment (REQ-BottleCutter-F-Build-0001).
"""
import tomllib


_READS = None              # while recording: the set of the parameters read (see record_reads)


def record_reads():
    """Starts recording which parameters are read (the leaf values, as 'section.key'). Returns a function that stops and returns the sorted list."""
    global _READS
    _READS = set()

    def stop():
        global _READS
        found = sorted(_READS)
        _READS = None
        return found
    return stop


def piece_of(key, grouped=("details",)):
    """The piece of the parameter file a parameter belongs to: its section, or the two first names for a section that only groups others (details.base)."""
    names = key.split(".")
    return ".".join(names[:2] if names[0] in grouped and len(names) > 2 else names[:1])


class ParameterError(Exception):
    """A parameter is missing, of the wrong type or out of range. The message names the parameter and the file."""


class Section:
    def __init__(self, path, data, source):
        object.__setattr__(self, "_path", path)
        object.__setattr__(self, "_data", data)
        object.__setattr__(self, "_source", source)

    def __getattr__(self, key):
        if key.startswith("_"):
            raise AttributeError(key)
        full = "%s.%s" % (self._path, key) if self._path else key
        if key not in self._data:
            raise ParameterError("missing parameter '%s' in %s" % (full, self._source))
        value = self._data[key]
        if _READS is not None and not isinstance(value, dict):
            _READS.add(full)
        return Section(full, value, self._source) if isinstance(value, dict) else value

    def __contains__(self, key):
        if _READS is not None:
            _READS.add("%s.%s" % (self._path, key) if self._path else key)           # the names in a section are read too (the coins of the catalogue)
        return key in self._data

    def get(self, key, default=None):
        return self._data.get(key, default)

    def as_dict(self):
        return dict(self._data)

    def positive(self, *keys):
        """Check that each named key is a number > 0; returns the section for chaining."""
        for key in keys:
            value = getattr(self, key)
            if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
                raise ParameterError("parameter '%s.%s' must be a number > 0, got %r (%s)" % (self._path, key, value, self._source))
        return self

    def one_of(self, key, choices):
        value = getattr(self, key)
        if value not in choices:
            raise ParameterError("parameter '%s.%s' must be one of %s, got %r (%s)" % (self._path, key, list(choices), value, self._source))
        return value


def _apply(data, dotted, value, source):
    keys = dotted.split(".")
    node = data
    for key in keys[:-1]:
        if key not in node or not isinstance(node[key], dict):
            raise ParameterError("cannot set '%s': no section '%s' in %s" % (dotted, key, source))
        node = node[key]
    if keys[-1] not in node:
        raise ParameterError("cannot set '%s': no such parameter in %s (override only changes an existing one)" % (dotted, source))
    node[keys[-1]] = value


def load(path, overrides=None):
    """Read a TOML parameter file. `overrides` maps 'section.key' to a TOML value written as text ("6.5", '"inline"', "[1.0, 2.0]"):
    used by the command line (--set) and by the mutation tool. Raises ParameterError if the file or an override is bad."""
    try:
        with open(path, "rb") as handle:
            data = tomllib.load(handle)
    except FileNotFoundError:
        raise ParameterError("parameter file not found: %s" % path) from None
    except tomllib.TOMLDecodeError as exc:
        raise ParameterError("parameter file %s is not valid TOML: %s" % (path, exc)) from None
    for dotted, text in (overrides or {}).items():
        try:
            value = tomllib.loads("v = " + text)["v"]
        except tomllib.TOMLDecodeError as exc:
            raise ParameterError("override %s=%s is not a TOML value: %s" % (dotted, text, exc)) from None
        _apply(data, dotted, value, path)
    return Section("", data, path)
