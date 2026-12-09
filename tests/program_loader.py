"""Run a tracker script and record the variables and text used by its print calls."""

import ast
import builtins
import io
import re
import runpy
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest


FIELDS = {
    "name": (str, r"\b(?:name|player|character|hero|avatar)\b"),
    "level": (int, r"\b(?:level|lvl|rank)\b"),
    "health": (float, r"\b(?:health|hp|hit points?)\b"),
    "lives": (int, r"\b(?:lives|life|attempts remaining)\b"),
    "key": (bool, r"\b(?:key|keys|unlocked|keycard)\b"),
}
STATUS = re.compile(r"\b(?:updated|new|after|final|current|changed|revised|latest|now)\b", re.I)
VALUE_TYPES = (str, int, float, bool)


@dataclass
class Printed:
    text: str
    values: dict
    names: set


def plain_name(name):
    return re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name).replace("_", " ").lower()


def field_labels(text):
    for field, (_, pattern) in FIELDS.items():
        if field == "name" and any(
            re.search(other_pattern, text, re.I)
            for other, (_, other_pattern) in FIELDS.items()
            if other != "name"
        ):
            pattern = r"\bname\b"
        if re.search(pattern, text, re.I):
            yield field


def show_value(text, value):
    if isinstance(value, bool):
        words = "true|yes|owned|present|acquired" if value else "false|no|absent|missing|none|not owned"
        return bool(re.search(rf"\b(?:{words})\b", text, re.I))
    if isinstance(value, (int, float)):
        numbers = re.findall(r"(?<![\w.])[+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?(?!\w)", text, re.I)
        return any(float(number) == pytest.approx(value) for number in numbers)
    return bool(re.search(rf"(?<!\w){re.escape(value)}(?!\w)", text, re.I)) if value else '""' in text or "''" in text


class TrackerRun:
    def __init__(self, namespace, events):
        self.namespace = namespace
        self.events = events

    def fields(self):
        names = {}
        candidates = set(self.namespace)
        for event in self.events:
            candidates.update(event.values)
        for name in sorted(name for name in candidates if not name.startswith("__")):
            for field in field_labels(plain_name(name)):
                names.setdefault(field, []).append(name)

        # A labeled print can identify a variable even when its name is too vague.
        for event in self.events:
            for field, remainder in labeled_values(event.text):
                if field in names:
                    continue
                matches = [
                    name for name in event.names & event.values.keys()
                    if show_value(remainder, event.values[name])
                ]
                if len(matches) == 1:
                    names[field] = matches
        return {field: options[0] for field, options in names.items()}

    def status_reports(self, fields, *, require_labels=True):
        """Find snapshots that print each of the five labeled values from variables."""
        seen = {}
        reports = []
        updated_label = False
        for index, event in enumerate(self.events):
            updated_label |= bool(STATUS.search(event.text))
            visible = labeled_values(event.text) if require_labels else (
                (field, event.text) for field in fields
            )
            for field, remainder in visible:
                name = fields.get(field)
                if name in event.names and name in event.values and show_value(remainder, event.values[name]):
                    seen[field] = event.values[name]
            if seen.keys() == FIELDS.keys():
                reports.append((index, seen, updated_label))
                seen = {}
                updated_label = False
        return reports


def labeled_values(text):
    for line in text.splitlines():
        labels = []
        for field in field_labels(line):
            pattern = FIELDS[field][1]
            if field == "name" and re.search(r"\bname\b", line, re.I):
                pattern = r"\bname\b"
            matches = list(re.finditer(pattern, line, re.I))
            explicit = [match for match in matches if re.match(r"\s*[:=]", line[match.end():])]
            match = (explicit or matches)[0]
            labels.append((match.start(), match.end(), field, bool(explicit)))
        if any(label[3] for label in labels):
            labels = [label for label in labels if label[3]]
        labels.sort()
        for index, (_, end, field, _) in enumerate(labels):
            stop = labels[index + 1][0] if index + 1 < len(labels) else len(line)
            yield field, line[end:stop]


def run_tracker(level, monkeypatch):
    path = Path(__file__).resolve().parents[1] / level / "main.py"
    assert path.is_file(), f"Create main.py in the {level} directory."
    tree = ast.parse(path.read_bytes(), filename=str(path))
    references = {}
    dependencies = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print":
            names = {part.id for part in ast.walk(node) if isinstance(part, ast.Name)}
            for line in range(node.lineno, node.end_lineno + 1):
                references.setdefault(line, set()).update(names - {"print"})
        if isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value is not None:
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            sources = {part.id for part in ast.walk(node.value) if isinstance(part, ast.Name)}
            for target in targets:
                if isinstance(target, ast.Name):
                    dependencies.setdefault(target.id, set()).update(sources)

    events = []
    real_print = builtins.print

    def record(*args, **kwargs):
        caller = sys._getframe(1)
        if caller.f_code.co_filename != str(path) or kwargs.get("file") not in (None, sys.stdout):
            return real_print(*args, **kwargs)
        buffer = io.StringIO()
        real_print(*args, **(kwargs | {"file": buffer}))
        names = set(references.get(caller.f_lineno, ()))
        pending = list(names)
        while pending:
            new = dependencies.get(pending.pop(), set()) - names
            pending.extend(new)
            names.update(new)
        values = {name: value for name, value in caller.f_locals.items() if type(value) in VALUE_TYPES}
        events.append(Printed(buffer.getvalue(), values, names))

    with monkeypatch.context() as patch:
        patch.setattr(builtins, "print", record)
        namespace = runpy.run_path(str(path), run_name="__main__")
    return TrackerRun({name: value for name, value in namespace.items()
                       if not name.startswith("__") and type(value) in VALUE_TYPES}, events)
