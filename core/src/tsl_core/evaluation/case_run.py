"""One case's reference set (the recordings its lexicon phrases list) and a leave-one-out run over it.

Draft phrases are included: this measures what the references can tell apart before review, and nothing here reaches
a user. The report records per phrase its language, status and number of takes, and the signers of the references.

Run: python -m tsl_core.evaluation.case_run disability-card [--method {nn,dtw}]
"""

import argparse
import logging
from collections import Counter

from tsl_core.evaluation.leave_one_out import METHODS, leave_one_out, summary
from tsl_core.evaluation.report import write_report
from tsl_core.lexicon import Lexicon
from tsl_core.recognition.references import load_references

logger = logging.getLogger(__name__)


def run(case: str, method: str) -> dict[str, object]:
    lexicon = Lexicon.load([case])
    phrases = [(catalog.case, phrase) for catalog in lexicon.catalogs for phrase in catalog.phrases]
    samples = load_references(phrase for _, phrase in phrases)
    return {
        "case": case,
        "phrases": [
            {
                "id": phrase.id,
                "catalog": catalog,
                "status": phrase.status,
                "language": phrase.language,
                "takes": len(phrase.references),
                "source": phrase.source.document if phrase.source else None,
            }
            for catalog, phrase in phrases
        ],
        "languages": dict(Counter(phrase.language for _, phrase in phrases)),
        "validated_phrases": sum(phrase.status == "validated" for _, phrase in phrases),
        "phrases_without_references": [phrase.id for _, phrase in phrases if not phrase.references],
        "signers": sorted({sequence.metadata.signer_id for _, _, sequence in samples}),
        **leave_one_out(samples, method),
    }


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("case")
    parser.add_argument("--method", choices=sorted(METHODS), default="dtw")
    args = parser.parse_args()
    report = run(args.case, args.method)
    path = write_report(f"case_run_{args.method}_{args.case}", report)
    logger.info(
        "%s %s: %d phrases (%d validated), %d references, signers %s; %s -> %s",
        args.method,
        args.case,
        len(report["phrases"]),
        report["validated_phrases"],
        report["references"],
        ", ".join(report["signers"]),
        summary(report),
        path,
    )


if __name__ == "__main__":
    main()
