import copy

import pytest

from tsl_core.contracts._json import ContractError
from tsl_core.contracts.lexicon import Source, catalog_to_dict, parse_catalog

CATALOG = {
    "lexicon_version": "1",
    "case": "disability-card",
    "phrases": [
        {
            "id": "want-disability-card",
            "text_msa": "أريد الحصول على بطاقة إعاقة",
            "text_darija": "نحبّ نطلّع بطاقة إعاقة",
            "gloss": "I WANT CARD DISABILITY",
            "language": "lst",
            "references": ["keypoints/djo-lst/schema-v1/254.npz"],
            "status": "draft",
            "theme": "disability_card",
            "source": {"document": "djo-lst:254"},
        }
    ],
    "reply_patterns": [
        {
            "id": "go-to-place",
            "examples": ["لازمك تمشي لـ البلدية"],
            "slots": [{"name": "place", "kind": "place"}],
            "gloss_template": ["must#1", "go#1", "{place}"],
            "level": 1,
            "status": "draft",
            "source": {"document": "https://www.social.gov.tn/", "section": "مكونات الملف"},
        }
    ],
    "signs": [
        {
            "id": "card#1",
            "gloss": "CARD",
            "language": "lst",
            "clip": "disability-card/card_1.mp4",
            "validated_by": ["reviewer-01"],
            "status": "validated",
            "direction": "both",
        }
    ],
}


def edited(path: tuple[str | int, ...], value: object) -> dict:
    data = copy.deepcopy(CATALOG)
    target = data
    for key in path[:-1]:
        target = target[key]
    if value is KeyError:
        del target[path[-1]]
    else:
        target[path[-1]] = value
    return data


def test_parses_all_entry_types_and_round_trips():
    catalog = parse_catalog(CATALOG)

    assert catalog.phrases[0].source == Source("djo-lst:254")
    assert catalog.reply_patterns[0].slots[0].kind == "place"
    assert catalog.signs[0].neutral_start_end is False
    assert parse_catalog(catalog_to_dict(catalog)) == catalog


@pytest.mark.parametrize(
    ("path", "value", "message"),
    [
        (("lexicon_version",), "2", "lexicon_version"),
        (("phrases", 0, "status"), "approved", "status"),
        (("phrases", 0, "colour"), "red", "unknown"),
        (("phrases", 0, "text_msa"), KeyError, "missing"),
        (("signs", 0, "id"), "card", "does not match"),  # sign ids need a sense
        (("signs", 0, "direction"), "agent", "direction"),
        (("signs", 0, "validated_by"), [], "validated sign"),
        (("reply_patterns", 0, "gloss_template"), ["must#1", "{day}"], "differ"),
        (("reply_patterns", 0, "gloss_template"), ["must"], "neither"),
        (("reply_patterns", 0, "level"), 4, "level"),
        (("reply_patterns", 0, "id"), "card#1", "does not match"),
    ],
)
def test_rejects_invalid_entries(path, value, message):
    with pytest.raises(ContractError, match=message):
        parse_catalog(edited(path, value))


def test_rejects_duplicate_ids_across_entry_types():
    data = edited(("phrases", 0, "id"), "go-to-place")
    with pytest.raises(ContractError, match="duplicate"):
        parse_catalog(data)


def test_draft_sign_may_lack_media_and_reviewer():
    data = edited(("signs", 0, "status"), "draft")
    del data["signs"][0]["clip"]
    data["signs"][0]["validated_by"] = []
    assert parse_catalog(data).signs[0].clip is None
