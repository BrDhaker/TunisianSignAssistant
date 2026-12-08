import copy
import json

import pytest

from tsl_core import config
from tsl_core.contracts.lexicon import parse_catalog
from tsl_core.lexicon import Lexicon, LexiconError

COMMON = {
    "lexicon_version": "1",
    "case": "common",
    "signs": [
        {"id": "hello#1", "gloss": "HELLO", "language": "lst", "status": "validated", "direction": "both",
         "clip": "common/hello.mp4", "validated_by": ["reviewer-01"]},
        {"id": "want#1", "gloss": "WANT", "language": "lst", "status": "draft", "direction": "citizen"},
    ],
}  # fmt: skip
CASE = {
    "lexicon_version": "1",
    "case": "card",
    "phrases": [
        {"id": "want-card", "text_msa": "أريد بطاقة", "gloss": "WANT CARD", "language": "lst", "status": "validated"},
        {"id": "lost-card", "text_msa": "فقدت البطاقة", "gloss": "LOST CARD", "language": "lst", "status": "draft"},
    ],
    "reply_patterns": [
        {"id": "greet", "examples": ["عسلامة"], "gloss_template": ["hello#1"], "level": 1, "status": "validated"},
        {"id": "go", "examples": ["امشي"], "gloss_template": ["go#1"], "level": 1, "status": "validated"},
    ],
    "signs": [{"id": "go#1", "gloss": "GO", "language": "lst", "status": "draft", "direction": "clerk"}],
}


def lexicon(common: dict = COMMON, case: dict = CASE) -> Lexicon:
    return Lexicon([parse_catalog(common), parse_catalog(case)])


def test_only_validated_entries_can_be_emitted():
    lx = lexicon()

    assert [p.id for p in lx.phrases()] == ["want-card"]
    assert [p.id for p in lx.reply_patterns()] == ["greet"]  # "go" is validated but its sign is a draft
    assert lx.sign("hello#1").clip == "common/hello.mp4"
    with pytest.raises(KeyError):
        lx.sign("go#1")
    assert sum(len(c.phrases) for c in lx.catalogs) == 2  # drafts stay readable for review


def test_ids_must_be_unique_across_catalogs():
    case = copy.deepcopy(CASE)
    case["signs"][0]["id"] = "hello#1"
    case["reply_patterns"][1]["gloss_template"] = ["hello#1"]
    with pytest.raises(LexiconError, match="more than one place"):
        lexicon(case=case)


def test_template_sign_must_exist():
    case = copy.deepcopy(CASE)
    case["reply_patterns"][1]["gloss_template"] = ["run#1"]
    with pytest.raises(LexiconError, match="unknown sign run#1"):
        lexicon(case=case)


def test_clerk_reply_cannot_use_a_citizen_sign():
    case = copy.deepcopy(CASE)
    case["reply_patterns"][1]["gloss_template"] = ["want#1"]
    with pytest.raises(LexiconError, match="citizen"):
        lexicon(case=case)


def test_load_checks_the_folder_name(tmp_path):
    for folder, data in (("common", COMMON), ("card", CASE)):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / "catalog.json").write_text(json.dumps(data), encoding="utf-8")
    assert len(Lexicon.load(["card"], root=tmp_path).catalogs) == 2

    (tmp_path / "other").mkdir()
    (tmp_path / "other" / "catalog.json").write_text(json.dumps(CASE), encoding="utf-8")
    with pytest.raises(LexiconError, match="declares case 'card'"):
        Lexicon.load(["other"], root=tmp_path)


def test_first_case_catalogs_load():
    lx = Lexicon.load(["disability-card"], root=config.LEXICON_CATALOG_DIR)

    assert [c.case for c in lx.catalogs] == ["common", "disability-card"]
    assert all(c.phrases and c.reply_patterns and c.signs for c in lx.catalogs)


def test_phrase_text_reaches_the_clerk_only_when_validated():
    lx = lexicon()

    message = lx.message_text("want-card")
    assert (message.phrase_id, message.text_msa, message.text_darija) == ("want-card", "أريد بطاقة", None)
    for draft_or_unknown in ("lost-card", "nothing"):
        with pytest.raises(KeyError, match="no validated phrase"):
            lx.message_text(draft_or_unknown)
