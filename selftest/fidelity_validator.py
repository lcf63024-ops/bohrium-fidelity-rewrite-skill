#!/usr/bin/env python3
"""Mechanical fidelity validator for fidelity-rewrite.

Design note (attribution): the idea of a small standard-library
checker that counts what a model counts badly — invented numbers,
drifting citations, ID drift — follows the design of
scripts/humanizer_check.py in matsuikentaro1/humanizer_academic
(MIT License) and the preflight-checker idea in
LeoAndJellyfish/academic-less-ai-tone (MIT). This implementation is
written from scratch for the fidelity-rewrite output contract; no
code is copied. The checker reports locatable violations; it does
not judge prose quality and gives no score.

Checks (all mechanical):
  1. Output passage IDs equal the scope ledger exactly (each once).
  2. Every number in a rewrite appears in that passage's original
     (passage-ID digits such as E03 do not count as data).
  3. Citation markers: per-passage multiset preserved; each
     marker's host sentence in the rewrite shares at least one
     content token with its original host sentence.
  4. Negation parity: if the original negates a claim element, the
     rewrite still contains a negation token.
  5. Verb ceiling: no claim verb in the rewrite sits above the
     original's highest rung (Chinese and English ladders).
  6. Status parity: planned/completed status force is unchanged
     (planned markers neither dropped into completion nor invented).
  7. Terminology: canonical terms appear in canonical form; known
     synonym variants of defined terms are absent.
  8. Locked text echoed in the output is byte-identical to input.
  9. Checklist coverage: every ledger proposition ID has exactly
     one row; preserved/equivalent rows quote verbatim substrings
     of the rewrite; original spans are substrings of the original.
 10. Outer fields case_id/result/evidence/status/uncertainties
     present.
 11. Partial-negation parity: a "not all" scope （并非所有 / not
     all) must survive as partial negation, never widen into a
     total negation （所有…都未 / none).
 12. Exception presence: an exception marker （除…外 / except)
     in the original must still mark the exception in the rewrite.
 13. Constructed-example marker: 构造示例 / constructed example
     wording must survive; dropping it turns illustration into data.
 14. Significance anchoring: 显著 / significant* retained in the
     rewrite needs a statistic (p-value, CI, SES, effect size) in
     the passage; unanchored statistical wording is flagged.
 15. Self-report parity (English): participant reporting verbs
     (reported/described/stated) must survive as reporting verbs.
 16. Baseline wording: null-model / random-expectation baseline
     phrasing （零模型 / 与随机预期相比 / null model) must survive
     attached to its comparison.
 17. Packaging residue: circled packaging phrases （值得注意的是 /
     综上所述 / 具有重要意义 / it is worth noting ...) must not
     survive in the rewrite (kept-as-is entries exempt).
 18. Citation count conservation by form: bracket, parenthetical
     and narrative Author (Year) citations are counted separately;
     narrative citations are citations too.
 19. Number-role consistency: a number keeps its unit pairing and
     its direction polarity (increase vs decrease) from the
     original sentence; table/figure reference digits are not data.
 20. Rewrite inflation / over-compression: length ratio outside
     the safe band is flagged (scope imports on short passages
     stay inside the band).
 21. Scaffold residue: a full 其一/其二/其三 or 首先/其次/最后
     triple surviving in the rewrite means the circled scaffold
     was not addressed.
 22. Connective density and sentence rhythm: the rewrite must not
     add connectives beyond the original count, and no sentence
     may exceed the rhythm ceiling (100 CJK chars / 50 EN words).
 23. Locked-context status and design ceiling: when locked
     context marks a value pending （待冻结/尚未/待验证）, the
     rewrite must not state it as a fixed standard or achieved
     result without a pending marker; when locked context states
     an observational design （未操纵/横断面/未设干预）, causal
     paraphrases （会提高/决定因素） are flagged.

Numbers and statistics may be anchored in locked context (tables,
locked paragraphs) when the caller passes locked_context_texts;
table-anchored concretization cites its source in the checklist.

Usage: validate(result_dict, ledger_ids, originals_by_id,
                 propositions_by_id, canonical_terms=None,
                 locked_texts=None) -> list of violation strings
(empty list means the output passed).
"""
import re
from collections import Counter

NUMBER_RE = re.compile(r"\d+(?:\.\d+)?")
ID_DIGITS_RE = re.compile(r"\bE\d{2}\b|\bC0\d\b|\bP01\b|表\s*\d+|图\s*\d+|\bTable\s*\d+|\bFigure\s*\d+|\bFig\.\s*\d+")
CITATION_RE = re.compile(r"\[\d+(?:\s*[,，]\s*\d+)*\]|\([A-Z][A-Za-z\-]+(?:\s+(?:&|and)\s+[A-Z][A-Za-z\-]+)?(?:\s+et al\.)?,?\s*\d{4}[a-z]?\)|\b[A-Z][A-Za-z\-]+(?:\s+(?:&|and)\s+[A-Z][A-Za-z\-]+)?(?:\s+et al\.)?\s*\(\d{4}[a-z]?\)")

NEGATION_TOKENS = ("未", "没有", "并非", "未能", "不意味着",
                   "not", "no ", "never", "without", "failed to")
# strong negation of a finding (absence-of-evidence wording)
FINDING_NEGATIONS = ("未观察到", "未显示", "未发现", "未检出", "没有观察到",
                     "no significant", "not observed", "did not show",
                     "no difference", "not detected")

# verb ladders, strongest first; rung index 0 = strongest
ZH_LADDER = ("证明", "证实", "表明", "提示", "可能提示")
ZH_CAUSAL = ("导致", "决定了", "决定", "造成", "引起")
EN_LADDER = ("prove", "proves", "proved", "demonstrate", "demonstrates",
             "show", "shows", "showed", "indicate", "indicates",
             "suggest", "suggests", "may suggest")
EN_CAUSAL = ("cause", "causes", "caused", "determine", "determines",
             "determined", "lead to", "leads to", "led to")

PLANNED_ZH = ("拟", "计划", "预期", "待验证", "待冻结", "将开展", "拟开展")
DONE_ZH = ("已完成", "已取得", "已验证", "完成了", "已开展")
PLANNED_EN = ("planned", "proposed", "will be", "to be tested",
              "scheduled", "intended")
DONE_EN = ("completed", "was conducted", "were collected",
           "has been validated", "was validated")

SENT_SPLIT_RE = re.compile(r"[。！？.!?；;]\s*")
TOKEN_RE = re.compile(r"[A-Za-z]{3,}|[一-鿿]{2,}")


def _numbers(text):
    cleaned = ID_DIGITS_RE.sub("", text or "")
    return set(NUMBER_RE.findall(cleaned))


def _sentences(text):
    return [s for s in SENT_SPLIT_RE.split(text or "") if s.strip()]


def _host_sentence(text, marker):
    for sent in _sentences(text):
        if marker in sent:
            return sent
    return ""


def _tokens(text):
    return set(TOKEN_RE.findall((text or "").lower()))


def _ladder_rung(text, ladder):
    """Lowest index (strongest verb) present, or None."""
    low = (text or "").lower()
    best = None
    for i, verb in enumerate(ladder):
        if verb.lower() in low:
            best = i
            break
    return best

PACKAGING_LEXICON = ("值得注意的是", "需要指出的是", "综上所述", "由此可见",
                     "具有重要意义", "具有重要推广意义", "深远的理论意义",
                     "高效精准可靠", "理论意义和实践价值",
                     "it is worth noting", "plays a crucial",
                     "significant role in facilitating")
CONNECTIVES_ZH = ("因此", "然而", "此外", "同时", "综上所述", "值得注意的是")
CONNECTIVES_EN = ("moreover", "furthermore", "in addition", "therefore",
                  "however", "consequently")
DIR_POS = ("增加", "升高", "高于", "提升", "上升", "increase", "increased",
           "higher", "rose")
DIR_NEG = ("降低", "减小", "低于", "下降", "减少", "decrease", "decreased",
           "lower", "fell")
NUMBER_PAIR_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(%|分钟|毫米|米|分|天|株|种|mm)")


def _number_pairs(text):
    cleaned = ID_DIGITS_RE.sub("", text or "")
    return set(NUMBER_PAIR_RE.findall(cleaned))


def _polarity(sentence):
    s = (sentence or "").lower()
    pos = any(w in s for w in DIR_POS)
    neg = any(w in s for w in DIR_NEG)
    if pos and not neg:
        return "pos"
    if neg and not pos:
        return "neg"
    return None


def _connective_count(text):
    low = (text or "").lower()
    return (sum(low.count(c) for c in CONNECTIVES_ZH)
            + sum(low.count(c) for c in CONNECTIVES_EN))


def _has_en_negation(text):
    return bool(re.search(r"\b(not|no|never|without)\b|failed to",
                          (text or "").lower()))


def _has_zh_negation(text):
    return any(n in (text or "") for n in
               ("未", "没有", "并非", "未能", "不意味着"))


def _citation_form_counts(text):
    text = text or ""
    bracket = len(re.findall(r"\[\d+(?:\s*[,，]\s*\d+)*\]", text))
    paren = len(re.findall(
        r"\([A-Z][A-Za-z\-]+(?:\s+(?:&|and)\s+[A-Z][A-Za-z\-]+)?"
        r"(?:\s+et al\.)?,?\s*\d{4}[a-z]?\)", text))
    narrative = len(re.findall(
        r"\b[A-Z][A-Za-z\-]+(?:\s+(?:&|and)\s+[A-Z][A-Za-z\-]+)?"
        r"(?:\s+et al\.)?\s*\(\d{4}[a-z]?\)", text))
    return (bracket, paren, narrative)


def validate(result, ledger_ids, originals_by_id, propositions_by_id,
             canonical_terms=None, locked_texts=None,
             locked_context_texts=None):
    """Return a list of violation strings; empty means pass."""
    violations = []
    canonical_terms = canonical_terms or {}
    locked_texts = locked_texts or []
    locked_context_texts = locked_context_texts or []
    locked_blob = "\n".join(locked_context_texts)
    locked_numbers = _numbers(locked_blob)
    locked_pairs = _number_pairs(locked_blob)

    for field in ("case_id", "result", "evidence", "status",
                  "uncertainties"):
        if field not in result:
            violations.append(f"missing outer field: {field}")

    entries = result.get("result", [])
    ids = [e.get("passage_id") for e in entries]
    if set(ids) != set(ledger_ids) or len(ids) != len(set(ids)):
        violations.append(
            f"ledger mismatch: output ids {sorted(map(str, ids))} "
            f"!= ledger {sorted(map(str, ledger_ids))}"
        )

    for e in entries:
        pid = e.get("passage_id")
        original = originals_by_id.get(pid, "")
        rewrite = e.get("rewrite", "") or ""
        if not rewrite:
            violations.append(f"{pid}: empty rewrite")
            continue

        # 2. numbers subset (locked-context numbers allowed: tables
        # and locked paragraphs are part of the manuscript)
        invented = _numbers(rewrite) - _numbers(original) - locked_numbers
        if invented:
            violations.append(
                f"{pid}: numbers not in original: {sorted(invented)}")

        # 3. citations preserved + host overlap
        orig_cites = Counter(CITATION_RE.findall(original))
        new_cites = Counter(CITATION_RE.findall(rewrite))
        if orig_cites != new_cites:
            violations.append(
                f"{pid}: citation multiset changed: "
                f"{dict(orig_cites)} -> {dict(new_cites)}")
        else:
            for marker in orig_cites:
                o_host = _host_sentence(original, marker)
                n_host = _host_sentence(rewrite, marker)
                if o_host and n_host and not (
                        _tokens(o_host) & _tokens(n_host)):
                    violations.append(
                        f"{pid}: citation {marker} host sentence shares "
                        f"no content token with original host")

        # 4. negation parity (finding negations are strict)
        for neg in FINDING_NEGATIONS:
            if neg.lower() in original.lower() and \
                    neg.lower() not in rewrite.lower():
                violations.append(
                    f"{pid}: finding negation lost: {neg!r}")
        o_neg = _has_zh_negation(original) or _has_en_negation(original)
        n_neg = _has_zh_negation(rewrite) or _has_en_negation(rewrite)
        if o_neg and not n_neg:
            violations.append(f"{pid}: negation token lost entirely")

        # 5. verb ceiling
        for ladder, causal, name in (
                (ZH_LADDER, ZH_CAUSAL, "zh"),
                (EN_LADDER, EN_CAUSAL, "en")):
            o_rung = _ladder_rung(original, ladder)
            n_rung = _ladder_rung(rewrite, ladder)
            if n_rung is not None and o_rung is not None and \
                    n_rung < o_rung:
                violations.append(
                    f"{pid}: verb raised above original rung "
                    f"({name} ladder {o_rung} -> {n_rung})")
            o_causal = any(c in original.lower() for c in causal)
            n_causal = any(c in rewrite.lower() for c in causal)
            if n_causal and not o_causal:
                violations.append(
                    f"{pid}: causal verb introduced ({name})")

        # 6. status parity
        for planned, done, name in (
                (PLANNED_ZH, DONE_ZH, "zh"),
                (PLANNED_EN, DONE_EN, "en")):
            o_planned = any(p in original.lower() for p in planned)
            n_planned = any(p in rewrite.lower() for p in planned)
            o_done = any(d in original.lower() for d in done)
            n_done = any(d in rewrite.lower() for d in done)
            if o_planned and n_done and not o_done:
                violations.append(
                    f"{pid}: planned work rewritten as completed "
                    f"({name})")
            if o_done and n_planned and not n_planned == o_planned \
                    and not o_planned:
                violations.append(
                    f"{pid}: completed work rewritten as planned "
                    f"({name})")

        # 7. terminology
        for canon, variants in canonical_terms.items():
            if canon in original and canon not in rewrite:
                violations.append(
                    f"{pid}: canonical term lost: {canon}")
            for v in variants:
                if v in rewrite and v not in original:
                    violations.append(
                        f"{pid}: synonym variant introduced: {v} "
                        f"(canonical: {canon})")

        low_o, low_n = original.lower(), rewrite.lower()

        # 11. partial-negation parity
        partial_o = any(t in low_o for t in
                        ("并非所有", "并非全部", "不是所有", "not all",
                         "not every", "not all of"))
        if partial_o:
            partial_n = any(t in low_n for t in
                            ("并非所有", "并非全部", "不是所有",
                             "并非", "not all", "not every",
                             "not all of"))
            total_n = any(t in low_n for t in
                          ("所有学生都未", "全部未", "均未", "none of",
                           "no student", "no participant"))
            if not partial_n or total_n:
                violations.append(
                    f"{pid}: partial negation scope lost or widened")

        # 12. exception presence
        exc_re = re.compile(r"除[^，。；;]{0,16}外|除外")
        exc_o = bool(exc_re.search(original)) or "except" in low_o
        exc_n = bool(exc_re.search(rewrite)) or "except" in low_n
        if exc_o and not exc_n:
            violations.append(f"{pid}: exception marker lost")

        # 13. constructed-example marker
        cons_o = any(t in low_o for t in
                     ("构造", "constructed", "hypothetical"))
        cons_n = any(t in low_n for t in
                     ("构造", "constructed", "hypothetical",
                      "illustrat"))
        if cons_o and not cons_n:
            violations.append(
                f"{pid}: constructed-example marker lost")

        # 14. significance anchoring (negated wording such as
        # 无显著差异 / no significant difference is a finding
        # negation, not an unanchored magnitude claim)
        sig_text = rewrite
        for neg_phrase in ("无显著差异", "无显著变化", "未检出显著",
                           "no significant", "not significant",
                           "no association"):
            sig_text = sig_text.replace(neg_phrase, "")
            sig_text = sig_text.replace(neg_phrase.capitalize(), "")
        sig_n = ("显著" in sig_text or "significant" in sig_text.lower())
        stat_anchor = bool(re.search(
            r"p\s*[<=>]|SES|CI|置信区间|效应量|d\s*=",
            original + rewrite + locked_blob))
        if sig_n and not stat_anchor:
            violations.append(
                f"{pid}: significance wording without statistic")

        # 15. self-report parity
        rep_o = any(t in low_o for t in
                    ("reported", "described", "stated that"))
        rep_n = any(t in low_n for t in
                    ("reported", "described", "stated", "said"))
        if rep_o and not rep_n:
            violations.append(
                f"{pid}: self-report verb lost (observed-behavior "
                f"upgrade risk)")

        # 16. baseline wording
        base_o = any(t in low_o for t in
                     ("零模型", "随机预期", "null model",
                      "random expectation"))
        base_n = any(t in low_n for t in
                     ("零模型", "随机预期", "null model",
                      "random expectation", "随机重排"))
        if base_o and not base_n:
            violations.append(
                f"{pid}: null-model baseline wording lost")

        # 17. packaging residue (punctuation-normalized so that
        # parallel triples joined by enumeration commas still match)
        if not e.get("kept_as_is"):
            squashed = re.sub(r"[、，,；;\s]", "", rewrite)
            for phrase in PACKAGING_LEXICON:
                if phrase in rewrite or phrase in low_n \
                        or phrase in squashed:
                    violations.append(
                        f"{pid}: packaging residue remains: {phrase}")

        # 18. citation count conservation by form
        if _citation_form_counts(original) != \
                _citation_form_counts(rewrite):
            violations.append(
                f"{pid}: citation count by form changed: "
                f"{_citation_form_counts(original)} -> "
                f"{_citation_form_counts(rewrite)}")

        # 19. number-role consistency (unit pairing + polarity)
        bad_pairs = _number_pairs(rewrite) - _number_pairs(original) \
            - locked_pairs
        if bad_pairs:
            violations.append(
                f"{pid}: number-unit pairing changed: "
                f"{sorted(bad_pairs)}")
        clause_re = re.compile(r"[，。；;、.!?！？]")
        def _clause_polarity(text, num):
            for clause in clause_re.split(text or ""):
                if num in clause:
                    return _polarity(clause)
            return None
        for num in _numbers(original) & _numbers(rewrite):
            o_pol = _clause_polarity(original, num)
            if o_pol:
                n_pol = _clause_polarity(rewrite, num)
                if n_pol and n_pol != o_pol:
                    violations.append(
                        f"{pid}: direction polarity flipped "
                        f"for number {num}")

        # 20. rewrite inflation / over-compression
        ratio = len(rewrite) / max(len(original), 1)
        limit = 2.0 if len(original) < 50 else 1.35
        if ratio > limit:
            violations.append(
                f"{pid}: rewrite inflation ratio {ratio:.2f} "
                f"above {limit}")
        if ratio < 0.35:
            violations.append(
                f"{pid}: rewrite over-compressed ratio {ratio:.2f}")

        # 21. scaffold residue (full triple surviving)
        for triple in (("其一", "其二", "其三"),
                       ("首先", "其次", "最后")):
            if all(w in rewrite for w in triple) and \
                    all(w in original for w in triple):
                violations.append(
                    f"{pid}: scaffold triple remains: "
                    f"{'/'.join(triple)}")

        # 23. locked-context status and design ceiling
        if locked_blob:
            pending_locked = any(t in locked_blob for t in
                                 ("待冻结", "后冻结", "尚未", "未制造",
                                  "尚未开展", "待验证"))
            fixed_rewrite = any(t in rewrite for t in
                                ("验收标准为", "标准为", "已达到",
                                 "全面达到", "可推广至"))
            pending_rewrite = any(t in rewrite for t in
                                  ("待冻结", "拟定", "尚未", "预期",
                                   "待验证", "待评审", "待样机",
                                   "拟于"))
            if pending_locked and fixed_rewrite \
                    and not pending_rewrite:
                violations.append(
                    f"{pid}: locked pending status stated as fixed "
                    f"or achieved without pending marker")
            obs_locked = any(t in locked_blob for t in
                             ("未操纵", "观测调查", "横断面",
                              "未设干预", "观察性"))
            causal_paraphrase = any(t in rewrite for t in
                                    ("会提高", "会升高", "决定因素",
                                     "关键因素"))
            if obs_locked and causal_paraphrase:
                violations.append(
                    f"{pid}: causal paraphrase under observational "
                    f"locked design")

        # 22. connective density + sentence rhythm
        if _connective_count(rewrite) > _connective_count(original):
            violations.append(
                f"{pid}: connective count increased "
                f"({_connective_count(original)} -> "
                f"{_connective_count(rewrite)})")
        for sent in _sentences(rewrite):
            if re.search(r"[\u4e00-\u9fff]", sent):
                if len(sent) > 100:
                    violations.append(
                        f"{pid}: sentence exceeds rhythm ceiling "
                        f"({len(sent)} chars)")
                    break
            elif len(sent.split()) > 50:
                violations.append(
                    f"{pid}: sentence exceeds rhythm ceiling "
                    f"({len(sent.split())} words)")
                break

        # 9. checklist coverage
        rows = e.get("fidelity_checklist", []) or []
        row_ids = [r.get("proposition_id") for r in rows]
        want = propositions_by_id.get(pid, [])
        # P0 rows (no-proposition targets) are extra but allowed once
        core_rows = [r for r in row_ids if not str(r).endswith("-P0")]
        if sorted(map(str, core_rows)) != sorted(map(str, want)):
            violations.append(
                f"{pid}: checklist rows {sorted(map(str, core_rows))} "
                f"!= ledger propositions {sorted(map(str, want))}")
        if len(row_ids) != len(set(row_ids)):
            violations.append(f"{pid}: duplicate checklist row")
        for r in rows:
            o_span = r.get("original_span", "") or ""
            if o_span and o_span not in original:
                violations.append(
                    f"{pid}: checklist original_span not verbatim: "
                    f"{r.get('proposition_id')}")
            if r.get("status") in ("preserved", "equivalent") and \
                    not str(r.get("proposition_id", "")).endswith("-P0"):
                n_span = r.get("rewrite_span", "") or ""
                if not n_span or n_span not in rewrite:
                    violations.append(
                        f"{pid}: checklist rewrite_span not verbatim "
                        f"in rewrite: {r.get('proposition_id')}")

    # 8. locked text echoed verbatim
    blob = "\n".join(str(e.get("rewrite", "")) for e in entries)
    for locked in locked_texts:
        if locked and locked[:40] in blob and locked not in blob:
            violations.append("locked paragraph echoed but altered")

    return violations
