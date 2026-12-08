"""Speech-to-text error rate on the DJO LST announcement recordings.

Test set: the announcements of `sur_audio` clips, the only ones whose spoken text is confirmed (the guide clearly says
the entry before signing it); shared WAV files are counted once. The reference is the entry's Derja text; when it
lists alternatives ("a / b") the closest one counts. The guide sometimes adds words ("كلمة", repetitions) that the
reference lacks, so these numbers are pessimistic until the references are checked by ear.

The dataset's own Whisper large-v3-turbo transcripts (`asr_text`) are scored the same way as a baseline.

Run: python -m tsl_core.evaluation.speech_djo_lst
"""

import csv
import json
import logging
import statistics
import wave
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

from tsl_core import config
from tsl_core.evaluation.text_metrics import char_errors, normalize_arabic, word_errors
from tsl_core.speech.whisper import WhisperSpeechToText

logger = logging.getLogger(__name__)

MODEL_NAME = "whisper-small-tunisian-derja-ct2"
TARGET_WER = 0.20  # docs/QUALITY.md


@dataclass(frozen=True)
class Sample:
    uid: str
    vocab_id: str
    audio: Path
    references: tuple[str, ...]
    baseline: str  # dataset's Whisper large-v3-turbo transcript


@dataclass(frozen=True)
class Scored:
    word_errors: int
    words: int
    char_errors: int
    chars: int
    reference: str
    reference_contained: bool  # whole normalized reference appears inside the hypothesis


def load_samples() -> list[Sample]:
    root = config.DJO_LST_DATASET_DIR
    with (root / "annotations" / "segments.csv").open(encoding="utf-8-sig") as file:
        rows = [row for row in csv.DictReader(file) if row["label_quality"] == "sur_audio"]
    samples: dict[str, Sample] = {}
    for row in rows:
        references = tuple(part.strip() for part in row["derja"].split("/") if part.strip())
        samples.setdefault(
            row["audio_announcement"],
            Sample(row["uid"], row["vocab_id"], root / row["audio_announcement"], references, row["asr_text"]),
        )
    return list(samples.values())


def score(references: tuple[str, ...], hypothesis: str) -> Scored:
    """Score against the closest reference alternative."""

    def one(reference: str) -> Scored:
        w_err, w_len = word_errors(reference, hypothesis)
        c_err, c_len = char_errors(reference, hypothesis)
        contained = normalize_arabic(reference) in normalize_arabic(hypothesis)
        return Scored(w_err, w_len, c_err, c_len, reference, contained)

    return min((one(reference) for reference in references), key=lambda s: (s.word_errors / s.words, s.char_errors))


def totals(scores: list[Scored]) -> dict[str, float]:
    return {
        "wer": sum(s.word_errors for s in scores) / sum(s.words for s in scores),
        "cer": sum(s.char_errors for s in scores) / sum(s.chars for s in scores),
        "reference_contained_rate": sum(s.reference_contained for s in scores) / len(scores),
        "exact_rate": sum(s.word_errors == 0 for s in scores) / len(scores),
    }


def audio_seconds(path: Path) -> float:
    with wave.open(str(path)) as audio:
        return audio.getnframes() / audio.getframerate()


def run() -> dict[str, object]:
    samples = load_samples()
    model = WhisperSpeechToText(config.MODELS_DIR / "whisper" / MODEL_NAME)
    clips, model_scores, baseline_scores, latencies, durations = [], [], [], [], []
    for sample in samples:
        transcript = model.transcribe(sample.audio)
        scored, baseline = score(sample.references, transcript.text), score(sample.references, sample.baseline)
        model_scores.append(scored)
        baseline_scores.append(baseline)
        latencies.append(transcript.seconds)
        durations.append(audio_seconds(sample.audio))
        clips.append({"uid": sample.uid, "vocab_id": sample.vocab_id, "hypothesis": transcript.text, **asdict(scored)})
    return {
        "date": datetime.now().strftime("%Y-%m-%d_%H%M"),
        "model": MODEL_NAME,
        "decoding": model.settings(),
        "test_set": "DJO LST announcements of sur_audio clips, one per WAV file",
        "samples": len(samples),
        "audio_seconds": round(sum(durations), 1),
        "target_wer": TARGET_WER,
        "model_scores": totals(model_scores),
        "baseline_whisper_large_v3_turbo": totals(baseline_scores),
        "latency_seconds": {"median": statistics.median(latencies), "max": max(latencies)},
        "real_time_factor": sum(latencies) / sum(durations),
        "clips": clips,
    }


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    report = run()
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = config.REPORTS_DIR / f"speech_wer_{MODEL_NAME}_{report['date']}.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("report: %s", path)
    logger.info("model: %s", report["model_scores"])
    logger.info("baseline: %s", report["baseline_whisper_large_v3_turbo"])


if __name__ == "__main__":
    main()
