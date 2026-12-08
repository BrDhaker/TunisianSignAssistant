"""A case's reference set: the schema v1 recordings each lexicon phrase lists (D-004, D-005).

The service builds it from `Lexicon.phrases()`, validated phrases only. Evaluation may pass draft phrases; what a
recognizer built on drafts outputs can never reach anyone, because `Lexicon.phrase` refuses drafts.
"""

from collections.abc import Iterable
from pathlib import Path

from tsl_core import config
from tsl_core.contracts.keypoint_schema import KeypointSequence, load_sequence
from tsl_core.contracts.lexicon import Phrase


def load_references(
    phrases: Iterable[Phrase], data_dir: Path = config.DATA_DIR
) -> list[tuple[str, str, KeypointSequence]]:
    """(reference path, phrase id, sequence) for every recording of every phrase, as `ReferenceMatcher` takes them."""
    return [(ref, phrase.id, load_sequence(data_dir / ref)) for phrase in phrases for ref in phrase.references]
