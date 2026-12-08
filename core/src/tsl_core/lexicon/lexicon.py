"""Lexicon loader. Only `validated` entries can be emitted (golden rule 5); drafts stay readable for review."""

import json
from collections.abc import Sequence
from pathlib import Path

from tsl_core import config
from tsl_core.contracts.lexicon import SENSE_ID, Catalog, Phrase, ReplyPattern, Sign, parse_catalog
from tsl_core.contracts.protocol import MessageText

COMMON = "common"
CATALOG_FILE = "catalog.json"


class LexiconError(ValueError):
    """Catalogs that are each valid but inconsistent together."""


class Lexicon:
    def __init__(self, catalogs: Sequence[Catalog]) -> None:
        self.catalogs = tuple(catalogs)  # every entry, drafts included: for review and coverage reports only
        entries = [e for c in self.catalogs for e in (*c.phrases, *c.reply_patterns, *c.signs)]
        ids = [entry.id for entry in entries]
        if duplicates := sorted({i for i in ids if ids.count(i) > 1}):
            raise LexiconError(f"ids defined in more than one place: {duplicates}")
        self._signs = {sign.id: sign for c in self.catalogs for sign in c.signs}
        self._phrases = {phrase.id: phrase for c in self.catalogs for phrase in c.phrases}
        for pattern in (p for c in self.catalogs for p in c.reply_patterns):
            for sign_id in (token for token in pattern.gloss_template if SENSE_ID.match(token)):
                if sign_id not in self._signs:
                    raise LexiconError(f"{pattern.id}: unknown sign {sign_id}")
                if self._signs[sign_id].direction == "citizen":
                    raise LexiconError(f"{pattern.id}: {sign_id} is a citizen's sign, not usable in a clerk reply")

    @classmethod
    def load(cls, cases: Sequence[str], root: Path = config.LEXICON_CATALOG_DIR) -> "Lexicon":
        """The shared `common` catalog plus the given cases."""
        catalogs = []
        for case in (COMMON, *cases):
            catalog = parse_catalog(json.loads((root / case / CATALOG_FILE).read_text(encoding="utf-8")))
            if catalog.case != case:
                raise LexiconError(f"{root / case / CATALOG_FILE}: declares case {catalog.case!r}")
            catalogs.append(catalog)
        return cls(catalogs)

    def phrases(self) -> tuple[Phrase, ...]:
        """Signer requests the recognizer may output."""
        return tuple(p for c in self.catalogs for p in c.phrases if p.status == "validated")

    def phrase(self, phrase_id: str) -> Phrase:
        """A validated phrase; anything else raises, so a draft's text never reaches the clerk."""
        phrase = self._phrases.get(phrase_id)
        if phrase is None or phrase.status != "validated":
            raise KeyError(f"{phrase_id}: no validated phrase")
        return phrase

    def message_text(self, phrase_id: str) -> MessageText:
        """The clerk's message for a phrase the signer confirmed."""
        phrase = self.phrase(phrase_id)
        return MessageText(phrase.id, phrase.text_msa, phrase.text_darija)

    def reply_patterns(self) -> tuple[ReplyPattern, ...]:
        """Clerk replies that can be signed: the pattern and every sign in its template are validated."""
        return tuple(
            p
            for c in self.catalogs
            for p in c.reply_patterns
            if p.status == "validated"
            and all(self._signs[t].status == "validated" for t in p.gloss_template if SENSE_ID.match(t))
        )

    def sign(self, sign_id: str) -> Sign:
        """A validated sign; anything else raises, so an unvalidated sign can never be shown."""
        sign = self._signs.get(sign_id)
        if sign is None or sign.status != "validated":
            raise KeyError(f"{sign_id}: no validated sign")
        return sign
