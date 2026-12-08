"""SpeechToText interface and its faster-whisper implementation (Tunisian Derja models)."""

import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Protocol

from faster_whisper import WhisperModel


@dataclass(frozen=True)
class Transcript:
    text: str
    seconds: float  # processing time, for the latency budget


class SpeechToText(Protocol):
    def transcribe(self, audio: Path) -> Transcript: ...


@dataclass(frozen=True)
class Decoding:
    """language="ar" because the model was fine-tuned with the Arabic token.

    VAD drops silence and noise the model otherwise fills with invented words; no_repeat_ngram_size stops the
    repetition loops seen on the first run (the same word decoded dozens of times in one segment).
    """

    compute_type: str = "int8"
    beam_size: int = 3
    language: str = "ar"
    vad_filter: bool = True
    no_repeat_ngram_size: int = 3


class WhisperSpeechToText:
    def __init__(self, model_dir: Path, decoding: Decoding = Decoding()) -> None:  # noqa: B008 - frozen dataclass
        self.decoding = decoding
        self._model = WhisperModel(str(model_dir), device="cpu", compute_type=decoding.compute_type)

    def transcribe(self, audio: Path) -> Transcript:
        started = time.perf_counter()
        segments, _ = self._model.transcribe(
            str(audio),
            language=self.decoding.language,
            task="transcribe",
            beam_size=self.decoding.beam_size,
            condition_on_previous_text=False,
            without_timestamps=True,
            vad_filter=self.decoding.vad_filter,
            no_repeat_ngram_size=self.decoding.no_repeat_ngram_size,
        )
        text = " ".join(segment.text.strip() for segment in segments).strip()
        return Transcript(text=text, seconds=time.perf_counter() - started)

    def settings(self) -> dict[str, object]:
        return {"device": "cpu", **asdict(self.decoding)}
