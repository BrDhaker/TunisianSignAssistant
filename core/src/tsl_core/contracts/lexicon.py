"""Lexicon format v1: one JSON catalog per case (docs/ARCHITECTURE.md, D-023).

Only the shape of one catalog is checked here. Whether referenced signs exist (possibly in `common/`) and are
validated is the lexicon loader's job, because it sees every catalog.
"""

import re
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from typing import Any

from tsl_core.contracts._json import (
    ContractError,
    as_object,
    check_keys,
    items,
    opt_str,
    req_bool,
    req_enum,
    req_int,
    req_str,
    string_item,
)

LEXICON_VERSION = "1"
STATUSES = ("draft", "validated", "rejected")
LANGUAGES = ("lst", "arsl-sa")
DIRECTIONS = ("citizen", "clerk", "both")
SLOT_KINDS = ("number", "day", "time", "date", "document", "place")
LEVELS = (1, 2, 3)

_SLUG = r"[a-z0-9]+(?:[-_][a-z0-9]+)*"
SLUG_ID = re.compile(rf"^{_SLUG}$")
SENSE_ID = re.compile(rf"^{_SLUG}#[1-9][0-9]*$")  # lemma#sense: homographs get different senses, never one id
_SLOT_TOKEN = re.compile(r"^\{([a-z_]+)\}$")


@dataclass(frozen=True)
class Source:
    """Where an entry's wording comes from, so a reviewer can check it (e.g. an official ministry sheet)."""

    document: str
    section: str | None = None


@dataclass(frozen=True)
class Phrase:
    """A signer request the recognizer can output."""

    id: str
    text_msa: str
    text_darija: str | None
    gloss: str
    language: str
    references: tuple[str, ...]  # schema v1 keypoint files under data/
    status: str
    theme: str | None = None
    source: Source | None = None


@dataclass(frozen=True)
class Slot:
    name: str
    kind: str


@dataclass(frozen=True)
class ReplyPattern:
    """A clerk reply: typical sentences, slots and the sign sequence shown to the signer."""

    id: str
    examples: tuple[str, ...]
    slots: tuple[Slot, ...]
    gloss_template: tuple[str, ...]  # sign ids (lemma#sense) and {slot} placeholders, in signing order
    facial_markers: tuple[str, ...]
    level: int
    status: str
    theme: str | None = None
    source: Source | None = None


@dataclass(frozen=True)
class Sign:
    id: str  # lemma#sense
    gloss: str
    language: str
    clip: str | None  # human signer video under data/lexicon/<case>/
    motion: str | None  # avatar motion file under data/lexicon/<case>/
    neutral_start_end: bool
    validated_by: tuple[str, ...]  # pseudonymous reviewer ids
    status: str
    direction: str  # whose messages may use the sign: a citizen's clip is not a clerk reply
    theme: str | None = None


@dataclass(frozen=True)
class Catalog:
    case: str
    phrases: tuple[Phrase, ...]
    reply_patterns: tuple[ReplyPattern, ...]
    signs: tuple[Sign, ...]


def _id(data: Mapping[str, Any], pattern: re.Pattern[str], where: str) -> str:
    value = req_str(data, "id", where)
    if not pattern.match(value):
        raise ContractError(f"{where}.id: {value!r} does not match {pattern.pattern}")
    return value


def _source(data: Mapping[str, Any], where: str) -> Source | None:
    if data.get("source") is None:
        return None
    source = as_object(data["source"], f"{where}.source")
    check_keys(source, {"document"}, {"section"}, f"{where}.source")
    return Source(req_str(source, "document", f"{where}.source"), opt_str(source, "section", f"{where}.source"))


def _phrase(value: object, where: str) -> Phrase:
    data = as_object(value, where)
    required = {"id", "text_msa", "gloss", "language", "status"}
    check_keys(data, required, {"text_darija", "references", "theme", "source"}, where)
    return Phrase(
        id=_id(data, SLUG_ID, where),
        text_msa=req_str(data, "text_msa", where),
        text_darija=opt_str(data, "text_darija", where),
        gloss=req_str(data, "gloss", where),
        language=req_enum(data, "language", LANGUAGES, where),
        references=items(data, "references", where, string_item),
        status=req_enum(data, "status", STATUSES, where),
        theme=opt_str(data, "theme", where),
        source=_source(data, where),
    )


def _slot(value: object, where: str) -> Slot:
    data = as_object(value, where)
    check_keys(data, {"name", "kind"}, set(), where)
    name = req_str(data, "name", where)
    if not re.fullmatch(r"[a-z_]+", name):
        raise ContractError(f"{where}.name: lowercase letters and _ only")
    return Slot(name, req_enum(data, "kind", SLOT_KINDS, where))


def _template_token(value: object, where: str) -> str:
    token = string_item(value, where)
    if not (SENSE_ID.match(token) or _SLOT_TOKEN.match(token)):
        raise ContractError(f"{where}: {token!r} is neither a sign id (lemma#sense) nor a {{slot}}")
    return token


def _reply_pattern(value: object, where: str) -> ReplyPattern:
    data = as_object(value, where)
    required = {"id", "examples", "gloss_template", "level", "status"}
    check_keys(data, required, {"slots", "facial_markers", "theme", "source"}, where)
    pattern = ReplyPattern(
        id=_id(data, SLUG_ID, where),
        examples=items(data, "examples", where, string_item),
        slots=items(data, "slots", where, _slot),
        gloss_template=items(data, "gloss_template", where, _template_token),
        facial_markers=items(data, "facial_markers", where, string_item),
        level=req_int(data, "level", where, min(LEVELS), max(LEVELS)),
        status=req_enum(data, "status", STATUSES, where),
        theme=opt_str(data, "theme", where),
        source=_source(data, where),
    )
    if not pattern.examples or not pattern.gloss_template:
        raise ContractError(f"{where}: examples and gloss_template must not be empty")
    declared = {slot.name for slot in pattern.slots}
    used = {m.group(1) for token in pattern.gloss_template if (m := _SLOT_TOKEN.match(token))}
    if used != declared:
        raise ContractError(f"{where}: slots {sorted(declared)} differ from template placeholders {sorted(used)}")
    return pattern


def _sign(value: object, where: str) -> Sign:
    data = as_object(value, where)
    required = {"id", "gloss", "language", "status", "direction"}
    check_keys(data, required, {"clip", "motion", "neutral_start_end", "validated_by", "theme"}, where)
    sign = Sign(
        id=_id(data, SENSE_ID, where),
        gloss=req_str(data, "gloss", where),
        language=req_enum(data, "language", LANGUAGES, where),
        clip=opt_str(data, "clip", where),
        motion=opt_str(data, "motion", where),
        neutral_start_end=req_bool(data, "neutral_start_end", where) if "neutral_start_end" in data else False,
        validated_by=items(data, "validated_by", where, string_item),
        status=req_enum(data, "status", STATUSES, where),
        direction=req_enum(data, "direction", DIRECTIONS, where),
        theme=opt_str(data, "theme", where),
    )
    if sign.status == "validated" and not (sign.validated_by and (sign.clip or sign.motion)):
        raise ContractError(f"{where}: a validated sign needs a reviewer in validated_by and a clip or motion")
    return sign


def parse_catalog(value: object) -> Catalog:
    data = as_object(value, "catalog")
    check_keys(data, {"lexicon_version", "case"}, {"phrases", "reply_patterns", "signs"}, "catalog")
    if data["lexicon_version"] != LEXICON_VERSION:
        raise ContractError(f"catalog.lexicon_version: expected {LEXICON_VERSION!r}, got {data['lexicon_version']!r}")
    case = req_str(data, "case", "catalog")
    if not SLUG_ID.match(case):
        raise ContractError(f"catalog.case: {case!r} does not match {SLUG_ID.pattern}")
    catalog = Catalog(
        case=case,
        phrases=items(data, "phrases", "catalog", _phrase),
        reply_patterns=items(data, "reply_patterns", "catalog", _reply_pattern),
        signs=items(data, "signs", "catalog", _sign),
    )
    ids = [entry.id for entry in (*catalog.phrases, *catalog.reply_patterns, *catalog.signs)]
    if duplicates := sorted({i for i in ids if ids.count(i) > 1}):
        raise ContractError(f"catalog: duplicate ids {duplicates}")
    return catalog


def catalog_to_dict(catalog: Catalog) -> dict[str, Any]:
    return {"lexicon_version": LEXICON_VERSION, **asdict(catalog)}
