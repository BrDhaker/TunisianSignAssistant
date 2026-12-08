from tsl_core.evaluation.speech_djo_lst import score, totals
from tsl_core.evaluation.text_metrics import char_errors, edit_distance, normalize_arabic, word_errors


def test_normalization_ignores_spelling_variants_and_diacritics():
    assert normalize_arabic("تفضّل، اقعد") == "تفضل اقعد"
    assert normalize_arabic("إستنى شويّة") == normalize_arabic("استني شوية")


def test_edit_distance():
    assert edit_distance("abc", "abc") == 0
    assert edit_distance("abc", "axc") == 1
    assert edit_distance([], ["a", "b"]) == 2


def test_word_and_char_errors():
    assert word_errors("ما فهمتكش", "ما فهمتكش") == (0, 2)
    assert word_errors("ما فهمتكش", "مافنتكش مافنتكش") == (2, 2)
    assert char_errors("سامحني", "سامحنى") == (0, 6)


def test_score_takes_the_closest_alternative_and_flags_containment():
    scored = score(("يعيشك", "برشا يعيشك"), "كلمة برشا يعيشك")
    assert scored.reference == "برشا يعيشك"
    assert (scored.word_errors, scored.words) == (1, 2)
    assert scored.reference_contained


def test_totals_pool_errors_over_reference_length():
    result = totals([score(("a b",), "a b"), score(("c d",), "x")])
    assert result["wer"] == 0.5
    assert result["exact_rate"] == 0.5
