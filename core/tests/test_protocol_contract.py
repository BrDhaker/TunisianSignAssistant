import json

import numpy as np
import pytest

from tsl_core.contracts._json import ContractError
from tsl_core.contracts.keypoint_schema import N_POINTS, SchemaKeypoints
from tsl_core.contracts.protocol import (
    Candidate,
    Error,
    KeypointsChunk,
    MessageText,
    ReplyAudio,
    ReplySigns,
    ReplyStatus,
    ReplyText,
    SignCandidates,
    SignConfirm,
    SignToken,
    VideoSubmit,
    message_to_dict,
    parse_message,
)

SIMPLE_MESSAGES = [
    VideoSubmit("uploads/abc.mp4"),
    SignCandidates((Candidate("want-disability-card", "أريد بطاقة إعاقة", 0.82),), needs_confirmation=True),
    SignConfirm("want-disability-card"),
    MessageText("want-disability-card", "أريد بطاقة إعاقة", None),
    ReplyText("لازمك تجيب مضمون ولادة"),
    ReplyAudio(b"RIFF\x00\x01"),
    ReplyStatus("لازمك تمشي للبلدية", "go-to-place", unsupported=False),
    ReplyStatus(None, None, unsupported=True),
    ReplySigns((SignToken("CARD", "card#1", None, "card_1.mp4"),), ("question_wh",), 1, "بطاقة"),
    Error("bad_request", "unknown phrase"),
]


@pytest.mark.parametrize("message", SIMPLE_MESSAGES, ids=lambda m: type(m).__name__)
def test_messages_round_trip_through_json(message):
    assert parse_message(json.loads(json.dumps(message_to_dict(message)))) == message


def test_keypoints_chunk_round_trips_with_mask():
    points = np.ones((2, N_POINTS, 3), dtype=np.float32)
    mask = np.ones((2, N_POINTS), dtype=bool)
    mask[1, 25:46] = False  # left hand lost in frame 1
    points[~mask] = np.nan
    chunk = KeypointsChunk(3, np.array([0.0, 0.04], dtype=np.float32), SchemaKeypoints(points, mask), final=False)

    wire = json.loads(json.dumps(message_to_dict(chunk)))
    parsed = parse_message(wire)

    assert wire["payload"]["points"][1][30] == [0.0, 0.0, 0.0]
    assert np.isnan(parsed.keypoints.points[1, 30]).all()
    assert np.array_equal(parsed.keypoints.mask, mask)
    assert parsed.seq == 3 and not parsed.final


def envelope(kind: str, payload: dict, version: str = "1") -> dict:
    return {"protocol_version": version, "type": kind, "payload": payload}


CHUNK_WRONG_SHAPE = {"seq": 0, "t": [0.0], "points": [[[0, 0, 0]]], "mask": [[True]], "final": True}
CANDIDATE_SCORE_TOO_HIGH = {"phrase_id": "a", "text_msa": "b", "score": 1.5}


@pytest.mark.parametrize(
    ("wire", "message"),
    [
        (envelope("error", {}, version="2"), "protocol_version"),
        (envelope("sign.guess", {}), "unknown"),
        (envelope("reply.status", {"unsupported": False}), "pattern_id"),
        (envelope("reply.audio", {"audio_b64": "AA==", "sample_rate": 8000}), "16000"),
        (envelope("sign.candidates", {"candidates": [CANDIDATE_SCORE_TOO_HIGH], "needs_confirmation": True}), "score"),
        (envelope("keypoints.chunk", CHUNK_WRONG_SHAPE), "shape"),
        (
            envelope(
                "reply.signs", {"tokens": [{"gloss": "CARD", "sign_id": "card#1"}], "level": 1, "fallback_text": "x"}
            ),
            "motion or a clip",
        ),
    ],
)
def test_rejects_invalid_messages(wire, message):
    with pytest.raises(ContractError, match=message):
        parse_message(wire)
