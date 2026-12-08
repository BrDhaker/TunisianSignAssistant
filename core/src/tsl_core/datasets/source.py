"""What every dataset adapter provides: its source videos and its annotated segments."""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Segment:
    uid: str
    video: str  # stem of the source video
    start_frame: int
    end_frame: int  # inclusive, as in both Tunisian datasets' annotations
    labels: dict[str, str]  # the dataset's own label fields, unvalidated


@dataclass(frozen=True)
class SourceSet:
    name: str
    root: Path  # holds source/<video>.mp4
    videos: tuple[str, ...]
    crop: tuple[int, int, int, int]  # useful area of the masters, same as the dataset's own extraction
    fps: float
    signer_id: str  # pseudonymized; each dataset has one signer
    load_segments: Callable[[], list[Segment]]
    sample_label: Callable[[dict[str, str]], str | None]  # recognition class of a segment, None if not a sample

    def video_path(self, video: str) -> Path:
        return self.root / "source" / f"{video}.mp4"


def frame_range(uid: str, start: str, end: str) -> tuple[int, int]:
    first, last = int(start), int(end)
    if not 0 <= first <= last:
        raise ValueError(f"{uid}: bad frame range {start}-{end}")
    return first, last
