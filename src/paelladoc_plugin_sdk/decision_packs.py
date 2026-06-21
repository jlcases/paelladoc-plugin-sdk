"""Public SDK contract for decision evidence pack recipes.

Decision packs are read-only reasoning recipes. They do not get direct access
to PAELLADOC internals; they declare what evidence they need and how the host
should shape retrieved context before an agent answers.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


DECISION_PACK_SCHEMA_VERSION = "1"

_KEY_RE = re.compile(r"^[a-z][a-z0-9_]{1,79}$")


class DecisionPackError(ValueError):
    """Raised when a decision-pack definition violates the SDK contract."""


@dataclass(frozen=True, slots=True)
class DecisionPackDefinition:
    plugin_id: str
    key: str
    label: str
    purpose: str
    input_schema: dict[str, Any]
    retrieval_plan: tuple[str, ...]
    required_sources: tuple[str, ...]
    scoring_rules: tuple[str, ...]
    missing_info_policy: str
    output_schema: dict[str, Any]
    prompt_contract: str
    source_path: Path


def load_decision_pack_definition_file(
    path: Path,
    *,
    plugin_id: str,
    source_path: Path,
) -> DecisionPackDefinition:
    raw = _read_json(path, field=f"decision_packs.{source_path.as_posix()}")
    if not isinstance(raw, dict):
        raise DecisionPackError(f"{source_path.as_posix()} must be a JSON object")
    _require_schema(raw, DECISION_PACK_SCHEMA_VERSION, field=source_path.as_posix())
    return DecisionPackDefinition(
        plugin_id=plugin_id,
        key=_key(raw.get("key"), f"{source_path.as_posix()}.key"),
        label=_bounded_string(raw.get("label"), f"{source_path.as_posix()}.label", max_len=80),
        purpose=_bounded_string(
            raw.get("purpose"),
            f"{source_path.as_posix()}.purpose",
            max_len=700,
        ),
        input_schema=_object(raw.get("input_schema"), f"{source_path.as_posix()}.input_schema"),
        retrieval_plan=_string_tuple(
            raw.get("retrieval_plan"),
            f"{source_path.as_posix()}.retrieval_plan",
            max_len=220,
            required=True,
        ),
        required_sources=_string_tuple(
            raw.get("required_sources"),
            f"{source_path.as_posix()}.required_sources",
            max_len=80,
            required=True,
        ),
        scoring_rules=_string_tuple(
            raw.get("scoring_rules"),
            f"{source_path.as_posix()}.scoring_rules",
            max_len=260,
            required=True,
        ),
        missing_info_policy=_bounded_string(
            raw.get("missing_info_policy"),
            f"{source_path.as_posix()}.missing_info_policy",
            max_len=700,
        ),
        output_schema=_object(raw.get("output_schema"), f"{source_path.as_posix()}.output_schema"),
        prompt_contract=_bounded_string(
            raw.get("prompt_contract"),
            f"{source_path.as_posix()}.prompt_contract",
            max_len=2_400,
        ),
        source_path=source_path,
    )


def _read_json(path: Path, *, field: str) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise DecisionPackError(f"{field} contains invalid JSON: {exc}") from exc


def _require_schema(raw: dict[str, object], expected: str, *, field: str) -> None:
    value = _bounded_string(raw.get("schema_version"), f"{field}.schema_version", max_len=20)
    if value != expected:
        raise DecisionPackError(f"{field}.schema_version must be {expected!r}")


def _key(raw: object, field: str) -> str:
    value = _bounded_string(raw, field, max_len=80)
    if not _KEY_RE.fullmatch(value):
        raise DecisionPackError(f"{field} must be snake_case text")
    return value


def _bounded_string(raw: object, field: str, *, max_len: int) -> str:
    if not isinstance(raw, str) or not raw.strip():
        raise DecisionPackError(f"{field} must be a non-empty string")
    value = raw.strip()
    if len(value) > max_len:
        raise DecisionPackError(f"{field} is too long")
    return value


def _object(raw: object, field: str) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise DecisionPackError(f"{field} must be an object")
    return {str(key): value for key, value in raw.items()}


def _string_tuple(
    raw: object,
    field: str,
    *,
    max_len: int,
    required: bool,
) -> tuple[str, ...]:
    if not isinstance(raw, list | tuple):
        raise DecisionPackError(f"{field} must be a list")
    values: list[str] = []
    for index, item in enumerate(raw):
        value = _bounded_string(item, f"{field}[{index}]", max_len=max_len)
        if value not in values:
            values.append(value)
    if required and not values:
        raise DecisionPackError(f"{field} must not be empty")
    return tuple(values)


__all__ = [
    "DECISION_PACK_SCHEMA_VERSION",
    "DecisionPackDefinition",
    "DecisionPackError",
    "load_decision_pack_definition_file",
]
