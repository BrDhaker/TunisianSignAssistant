"""Message protocol v1 between the clients (browser simulation, Android) and the core (docs/ARCHITECTURE.md).

Every message is a JSON envelope {"protocol_version": "1", "type": ..., "payload": {...}}.
"""

import base64
import binascii
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from tsl_core.contracts._json import (
    ContractError,
    as_object,
    check_keys,
    items,
    opt_str,
    req_bool,
    req_float,
    req_int,
    req_str,
    string_item,
)
from tsl_core.contracts.keypoint_schema import N_POINTS, SchemaKeypoints
from tsl_core.contracts.lexicon import LEVELS

PROTOCOL_VERSION = "1"
AUDIO_SAMPLE_RATE = 16_000  # mono PCM for reply.audio


@dataclass(frozen=True)
class VideoSubmit:
    """Simulation only: a recorded video the core extracts keypoints from."""

    video_ref: str


@dataclass(frozen=True)
class KeypointsChunk:
    """Android: schema v1 frames extracted on the phone. In JSON, masked points are sent as 0 and the mask decides."""

    seq: int
    t: np.ndarray  # (T,) seconds
    keypoints: SchemaKeypoints
    final: bool


@dataclass(frozen=True)
class Candidate:
    phrase_id: str
    text_msa: str
    score: float


@dataclass(frozen=True)
class SignCandidates:
    candidates: tuple[Candidate, ...]
    needs_confirmation: bool


@dataclass(frozen=True)
class SignConfirm:
    phrase_id: str


@dataclass(frozen=True)
class MessageText:
    phrase_id: str
    text_msa: str
    text_darija: str | None


@dataclass(frozen=True)
class ReplyText:
    text: str


@dataclass(frozen=True)
class ReplyAudio:
    audio: bytes  # 16 kHz mono 16-bit PCM WAV, base64 in JSON


@dataclass(frozen=True)
class ReplyStatus:
    """Exactly one of pattern_id and unsupported says what happened to the reply."""

    transcript: str | None
    pattern_id: str | None
    unsupported: bool


@dataclass(frozen=True)
class SignToken:
    gloss: str
    sign_id: str
    motion: str | None
    clip: str | None


@dataclass(frozen=True)
class ReplySigns:
    tokens: tuple[SignToken, ...]
    facial_markers: tuple[str, ...]
    level: int
    fallback_text: str  # always shown under the signs


@dataclass(frozen=True)
class Error:
    code: str
    message: str


Message = (
    VideoSubmit
    | KeypointsChunk
    | SignCandidates
    | SignConfirm
    | MessageText
    | ReplyText
    | ReplyAudio
    | ReplyStatus
    | ReplySigns
    | Error
)


def _video_submit(p: Mapping[str, Any], w: str) -> VideoSubmit:
    check_keys(p, {"video_ref"}, set(), w)
    return VideoSubmit(req_str(p, "video_ref", w))


def _array(value: object, shape: tuple[int, ...], dtype: type, where: str) -> np.ndarray:
    try:
        array = np.asarray(value, dtype=dtype)
    except (TypeError, ValueError) as error:
        raise ContractError(f"{where}: not a numeric array") from error
    if array.shape != shape:
        raise ContractError(f"{where}: expected shape {shape}, got {array.shape}")
    return array


def _keypoints_chunk(p: Mapping[str, Any], w: str) -> KeypointsChunk:
    check_keys(p, {"seq", "t", "points", "mask", "final"}, set(), w)
    frames = len(p["t"]) if isinstance(p["t"], list) else -1
    t = _array(p["t"], (frames,), np.float32, f"{w}.t")
    points = _array(p["points"], (frames, N_POINTS, 3), np.float32, f"{w}.points")
    mask = _array(p["mask"], (frames, N_POINTS), bool, f"{w}.mask")
    if not all(isinstance(v, bool) for row in p["mask"] for v in row):
        raise ContractError(f"{w}.mask: expected true or false values")
    points[~mask] = np.nan
    return KeypointsChunk(req_int(p, "seq", w, 0), t, SchemaKeypoints(points, mask), req_bool(p, "final", w))


def _candidate(value: object, w: str) -> Candidate:
    p = as_object(value, w)
    check_keys(p, {"phrase_id", "text_msa", "score"}, set(), w)
    return Candidate(req_str(p, "phrase_id", w), req_str(p, "text_msa", w), req_float(p, "score", w, 0.0, 1.0))


def _sign_candidates(p: Mapping[str, Any], w: str) -> SignCandidates:
    check_keys(p, {"candidates", "needs_confirmation"}, set(), w)
    return SignCandidates(items(p, "candidates", w, _candidate), req_bool(p, "needs_confirmation", w))


def _sign_confirm(p: Mapping[str, Any], w: str) -> SignConfirm:
    check_keys(p, {"phrase_id"}, set(), w)
    return SignConfirm(req_str(p, "phrase_id", w))


def _message_text(p: Mapping[str, Any], w: str) -> MessageText:
    check_keys(p, {"phrase_id", "text_msa"}, {"text_darija"}, w)
    return MessageText(req_str(p, "phrase_id", w), req_str(p, "text_msa", w), opt_str(p, "text_darija", w))


def _reply_text(p: Mapping[str, Any], w: str) -> ReplyText:
    check_keys(p, {"text"}, set(), w)
    return ReplyText(req_str(p, "text", w))


def _reply_audio(p: Mapping[str, Any], w: str) -> ReplyAudio:
    check_keys(p, {"audio_b64", "sample_rate"}, set(), w)
    if p["sample_rate"] != AUDIO_SAMPLE_RATE:
        raise ContractError(f"{w}.sample_rate: expected {AUDIO_SAMPLE_RATE}")
    try:
        audio = base64.b64decode(req_str(p, "audio_b64", w), validate=True)
    except binascii.Error as error:
        raise ContractError(f"{w}.audio_b64: not base64") from error
    return ReplyAudio(audio)


def _reply_status(p: Mapping[str, Any], w: str) -> ReplyStatus:
    check_keys(p, {"unsupported"}, {"transcript", "pattern_id"}, w)
    status = ReplyStatus(opt_str(p, "transcript", w), opt_str(p, "pattern_id", w), req_bool(p, "unsupported", w))
    if (status.pattern_id is None) != status.unsupported:
        raise ContractError(f"{w}: give a pattern_id or set unsupported, not both or neither")
    return status


def _sign_token(value: object, w: str) -> SignToken:
    p = as_object(value, w)
    check_keys(p, {"gloss", "sign_id"}, {"motion", "clip"}, w)
    token = SignToken(req_str(p, "gloss", w), req_str(p, "sign_id", w), opt_str(p, "motion", w), opt_str(p, "clip", w))
    if not (token.motion or token.clip):
        raise ContractError(f"{w}: a token needs a motion or a clip")
    return token


def _reply_signs(p: Mapping[str, Any], w: str) -> ReplySigns:
    check_keys(p, {"tokens", "level", "fallback_text"}, {"facial_markers"}, w)
    return ReplySigns(
        tokens=items(p, "tokens", w, _sign_token),
        facial_markers=items(p, "facial_markers", w, string_item),
        level=req_int(p, "level", w, min(LEVELS), max(LEVELS)),
        fallback_text=req_str(p, "fallback_text", w),
    )


def _error(p: Mapping[str, Any], w: str) -> Error:
    check_keys(p, {"code", "message"}, set(), w)
    return Error(req_str(p, "code", w), req_str(p, "message", w))


_PARSERS: dict[str, tuple[type, Callable[[Mapping[str, Any], str], Message]]] = {
    "video.submit": (VideoSubmit, _video_submit),
    "keypoints.chunk": (KeypointsChunk, _keypoints_chunk),
    "sign.candidates": (SignCandidates, _sign_candidates),
    "sign.confirm": (SignConfirm, _sign_confirm),
    "message.text": (MessageText, _message_text),
    "reply.text": (ReplyText, _reply_text),
    "reply.audio": (ReplyAudio, _reply_audio),
    "reply.status": (ReplyStatus, _reply_status),
    "reply.signs": (ReplySigns, _reply_signs),
    "error": (Error, _error),
}
_TYPES = {cls: name for name, (cls, _) in _PARSERS.items()}


def parse_message(value: object) -> Message:
    envelope = as_object(value, "message")
    check_keys(envelope, {"protocol_version", "type", "payload"}, set(), "message")
    if envelope["protocol_version"] != PROTOCOL_VERSION:
        raise ContractError(f"message.protocol_version: expected {PROTOCOL_VERSION!r}")
    kind = envelope["type"]
    if kind not in _PARSERS:
        raise ContractError(f"message.type: unknown {kind!r}")
    return _PARSERS[kind][1](as_object(envelope["payload"], kind), kind)


def _payload(message: Message) -> dict[str, Any]:
    if isinstance(message, KeypointsChunk):
        mask = message.keypoints.mask
        return {
            "seq": message.seq,
            "t": message.t.tolist(),
            "points": np.where(mask[..., None], message.keypoints.points, 0.0).tolist(),
            "mask": mask.tolist(),
            "final": message.final,
        }
    if isinstance(message, ReplyAudio):
        return {"audio_b64": base64.b64encode(message.audio).decode("ascii"), "sample_rate": AUDIO_SAMPLE_RATE}
    return asdict(message)


def message_to_dict(message: Message) -> dict[str, Any]:
    return {"protocol_version": PROTOCOL_VERSION, "type": _TYPES[type(message)], "payload": _payload(message)}
