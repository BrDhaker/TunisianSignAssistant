"""Strict reading of untrusted JSON objects into contract fields; every error names the bad field."""

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

T = TypeVar("T")


class ContractError(ValueError):
    """A JSON document does not match its contract."""


def as_object(value: object, where: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ContractError(f"{where}: expected an object")
    return value


def check_keys(data: Mapping[str, Any], required: set[str], optional: set[str], where: str) -> None:
    """Missing keys and unknown keys (usually typos) are both errors."""
    if missing := required - data.keys():
        raise ContractError(f"{where}: missing {sorted(missing)}")
    if unknown := data.keys() - required - optional:
        raise ContractError(f"{where}: unknown {sorted(unknown)}")


def req_str(data: Mapping[str, Any], key: str, where: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ContractError(f"{where}.{key}: expected a non-empty string")
    return value


def opt_str(data: Mapping[str, Any], key: str, where: str) -> str | None:
    return None if data.get(key) is None else req_str(data, key, where)


def req_int(data: Mapping[str, Any], key: str, where: str, minimum: int, maximum: int | None = None) -> int:
    value = data.get(key)
    too_big = maximum is not None and isinstance(value, int) and value > maximum
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum or too_big:
        raise ContractError(f"{where}.{key}: expected an integer in [{minimum}, {maximum or '∞'}]")
    return value


def req_float(data: Mapping[str, Any], key: str, where: str, minimum: float, maximum: float) -> float:
    value = data.get(key)
    if isinstance(value, bool) or not isinstance(value, int | float) or not minimum <= value <= maximum:
        raise ContractError(f"{where}.{key}: expected a number in [{minimum}, {maximum}]")
    return float(value)


def req_bool(data: Mapping[str, Any], key: str, where: str) -> bool:
    value = data.get(key)
    if not isinstance(value, bool):
        raise ContractError(f"{where}.{key}: expected true or false")
    return value


def req_enum(data: Mapping[str, Any], key: str, allowed: tuple[str, ...], where: str) -> str:
    value = data.get(key)
    if value not in allowed:
        raise ContractError(f"{where}.{key}: expected one of {list(allowed)}")
    return value


def items(data: Mapping[str, Any], key: str, where: str, parse: Callable[[object, str], T]) -> tuple[T, ...]:
    """A list field (absent means empty), each item parsed with its own path."""
    value = data.get(key, [])
    if not isinstance(value, list | tuple):
        raise ContractError(f"{where}.{key}: expected a list")
    return tuple(parse(item, f"{where}.{key}[{index}]") for index, item in enumerate(value))


def string_item(value: object, where: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ContractError(f"{where}: expected a non-empty string")
    return value
