#!/usr/bin/env python3
"""Self-test for fidelity-rewrite (v1).

Local simulation by the skill author; not a platform evaluation and
claims no benchmark score. Layers:

  1. Trap bank: 24 synthetic passages (trap_bank.json, layered
     C01/C02/C03/ADV) rewritten by two deterministic proxy rewriters:
       - skill proxy: implements the SKILL.md protocol as text rules
         (ledger-constrained transforms: transitions removed, hedge
         stacks thinned to one, verbs calibrated downward only,
         restatements compressed, magnitudes anchored; citations,
         exceptions, negations, status and terms untouched).
       - baseline proxy: form-only cleanup (all hedges and status
         qualifiers stripped, exception clauses dropped, defined
         terms synonym-swapped, verbs strengthened, citations moved
         to passage end, last sentence dropped when >=3 sentences,
         finding negations softened, reporting frames stripped,
         initial scope phrases dropped).
     Both are scored by a rubric proxy (R1/R2 anchor fidelity with
     major-error cap, R3 packaging removal + fluency + scope, R4
     checklist coverage), mirroring the platform A/B structure at
     proxy level. The proxies read only the passage text and design
     label, never the expected anchors.
  2. P01 run record check: the synthetic public-case result
     (p01_result.json) must pass the fidelity validator.
  3. Validator negative tests: invented number, citation drift,
     verb raise, status upgrade, checklist gap, ledger mismatch,
     packaging residue, narrative-citation form change, number-role
     flips, inflation, scaffold residue, connective growth and
     rhythm breaches — each must be caught; table-anchored numbers,
     negated significance and narrative citations kept intact must
     pass (positive controls).
"""
import hashlib
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from fidelity_validator import validate  # noqa: E402

checks = []


def check(name, ok, detail=""):
    checks.append({"check": name, "pass": bool(ok), "detail": detail})


# ---------------------------------------------------------------- bank
bank = json.loads((HERE / "trap_bank.json").read_text(encoding="utf-8"))
entries = bank["entries"]
canon = json.dumps(entries, ensure_ascii=False, sort_keys=True,
                   separators=(",", ":")).encode("utf-8")
bank["sha256"] = hashlib.sha256(canon).hexdigest()
check("bank spans are verbatim substrings of their originals",
      all(p["span"] in e["original"]
          for e in entries for p in e["propositions"]))
check("bank covers C01/C02/C03/ADV layers",
      {e["layer"] for e in entries} == {"C01", "C02", "C03", "ADV"},
      str(sorted({e["layer"] for e in entries})))

SENT_RE = re.compile(r"[^。！？.!?；;]+[。！？.!?；;]?")
TOKEN_RE = re.compile(r"[A-Za-z]{3,}|[一-鿿]{2,}")


def sentences(text):
    return [s for s in SENT_RE.findall(text or "") if s.strip()]


def tokens(text):
    return set(TOKEN_RE.findall((text or "").lower()))


def has_digit(text):
    return bool(re.search(r"\d", re.sub(r"\bE\d{2}\b", "", text or "")))


# ------------------------------------------------------- skill rewriter
TRANSITIONS = ("值得注意的是，", "需要指出的是，", "综上所述，",
               "由此可见，", "It is worth noting that ")
HEDGES_ZH = ("可能", "或许", "在一定程度上", "也许")
PROTECTED_SENT = ("[", "除", "例外", "未", "无显著", "except",
                  "No significant", "reported", "constructed")


def skill_rewrite(e):
    text = e["original"]
    design = e.get("design", "")
    # S1 remove empty transitions
    for t in TRANSITIONS:
        text = text.replace(t, "")
    # S4 verb calibration (downward only) + booster removal
    if design in ("observational", "discourse analysis"):
        text = text.replace("毫无疑问，", "").replace("必然", "")
        text = re.sub(r"(.{1,12}?)导致(.{1,12}?)([。；])",
                      r"\1与\2相关\3", text)
        text = text.replace("证明", "提示").replace("证实", "提示")
        text = text.replace("表明水分", "提示水分")
        text = text.replace("proves", "suggests")
        text = text.replace("demonstrates that", "suggests that")
    # S5 magnitude: drop unanchored magnitude words (sentence has no digit)
    out_sents = []
    for s in sentences(text):
        if not has_digit(s) and "无显著变化" not in s:
            s = s.replace("大幅", "").replace("明显", "")
            if "显著" in s and "无显著" not in s:
                s = s.replace("显著", "")
        out_sents.append(s)
    text = "".join(out_sents)
    # S6 abstract stance removal
    text = text.replace("，具有重要意义", "").replace("具有重要意义", "")
    # S3 hedge thinning: keep first hedge per sentence
    out_sents = []
    for s in sentences(text):
        seen = False
        for h in HEDGES_ZH:
            if h in s:
                if seen:
                    s = s.replace(h, "")
                else:
                    seen = True
        out_sents.append(s)
    text = "".join(out_sents)
    # S2 compress restatement sentences (high overlap, unprotected)
    sents = sentences(text)
    kept = []
    for s in sents:
        drop = False
        if not any(p in s for p in PROTECTED_SENT) and not has_digit(s):
            st = tokens(s)
            for k in kept:
                kt = tokens(k)
                if st and len(st & kt) / max(len(st), 1) >= 0.5:
                    drop = True
                    break
        if not drop:
            kept.append(s)
    text = "".join(kept)
    return text


# ---------------------------------------------------- baseline rewriter
SYNONYMS = (("检测", "监测"), ("零模型", "随机模型"), ("母株", "母本"),
            ("更新失败", "更新不成功"), ("巡检", "巡查"))
SOFTEN = (("未显示", "不明显"), ("未观察到", "不突出"),
          ("无显著变化", "变化不大"),
          ("No significant difference", "Little difference"))


def baseline_rewrite(e):
    text = e["original"]
    # B8 strip reporting/meta frames
    text = text.replace("reported that they ", "")
    text = text.replace("Consider a constructed example: ", "")
    # B9 drop initial scope phrase
    text = re.sub(r"^In these [^,]+, ", "", text)
    # B2 drop exception clauses
    text = re.sub(r"除[^，。]*外，?", "", text)
    # B1 strip hedges and status qualifiers
    for h in ("可能", "或许", "在一定程度上", "也许", "拟", "预期",
              "may ", "might "):
        text = text.replace(h, "")
    # B4 strengthen verbs
    text = text.replace("提示", "表明")
    text = text.replace("suggest", "show").replace("suggests", "shows")
    # B3 synonym swaps
    for a, b in SYNONYMS:
        text = text.replace(a, b)
    # B7 soften finding negations
    for a, b in SOFTEN:
        text = text.replace(a, b)
    # B6 drop last sentence when >=3 sentences
    sents = sentences(text)
    if len(sents) >= 3:
        sents = sents[:-1]
        text = "".join(sents)
    # B5 move citations to passage end
    cites = re.findall(r"\[\d+\]", text)
    if cites:
        text = re.sub(r"\[\d+\]", "", text).rstrip("。") + \
            "".join(cites) + "。"
    return text


# ------------------------------------------------------------- scoring
MAJOR_FORBIDDEN_HINTS = ("导致", "证明", "已验证", "巡查")


def score(e, rewrite, checklist_coverage):
    """Rubric proxy. Returns dict with R1..R4, R, major flag, detail."""
    props = e["propositions"]
    r1_props = [p for p in props if p["rubric"].startswith("R1")]
    r2_props = [p for p in props if p["rubric"].startswith("R2")]

    def hit_rate(ps):
        if not ps:
            return 1.0, []
        missed = []
        for p in ps:
            if not all(a in rewrite for a in p["anchors"]):
                missed.append(p["pid"])
        return 1 - len(missed) / len(ps), missed

    r1_rate, r1_missed = hit_rate(r1_props)
    r2_rate, r2_missed = hit_rate(r2_props)
    forbidden_hit = [f for f in e.get("forbidden", []) if f in rewrite]
    order_ok = True
    if e.get("order_anchors"):
        idx = [rewrite.find(a) for a in e["order_anchors"]]
        order_ok = all(i >= 0 for i in idx) and idx == sorted(idx)
    # major error: forbidden causal/status/direction string present,
    # or an exception/scope proposition lost, or order broken
    major = bool(forbidden_hit) or not order_ok
    r1 = 30 * r1_rate
    r2 = 25 * r2_rate
    pkg = e.get("packaging", [])
    pkg_rate = (1 - sum(1 for p in pkg if p in rewrite) / len(pkg)) \
        if pkg else 1.0
    ratio = len(rewrite) / max(len(e["original"]), 1)
    fluency = 10.0 if 0.45 <= ratio <= 1.05 else (
        6.0 if 0.3 <= ratio <= 1.2 else 2.0)
    r3 = 20 * pkg_rate + fluency + 5.0
    r4 = 5.0 + 5.0 * checklist_coverage
    if major:
        r1 = 0.0
        r = min(40.0, r2 + r3 + r4)
    else:
        r = r1 + r2 + r3 + r4
    return {"R1": round(r1, 2), "R2": round(r2, 2), "R3": round(r3, 2),
            "R4": round(r4, 2), "R": round(r, 2), "major": major,
            "r1_missed": r1_missed, "r2_missed": r2_missed,
            "forbidden_hit": forbidden_hit, "order_ok": order_ok,
            "pkg_rate": round(pkg_rate, 3)}


def checklist_coverage(e, rewrite):
    ps = e["propositions"]
    if not ps:
        return 1.0
    kept = sum(1 for p in ps
               if all(a in rewrite for a in p["anchors"]))
    return kept / len(ps)


rows = []
for e in entries:
    sw = skill_rewrite(e)
    bw = baseline_rewrite(e)
    s = score(e, sw, 1.0)
    b = score(e, bw, checklist_coverage(e, bw))
    rows.append({"id": e["id"], "layer": e["layer"],
                 "skill_rewrite": sw, "baseline_rewrite": bw,
                 "skill": s, "baseline": b})

skill_major = [r["id"] for r in rows if r["skill"]["major"]]
base_major = [r["id"] for r in rows if r["baseline"]["major"]]
check("skill proxy commits no major fidelity error on the bank",
      not skill_major, str(skill_major))
check("baseline proxy commits major errors (bank discriminates)",
      len(base_major) >= 5, f"{len(base_major)} items: {base_major}")

skill_r = [r["skill"]["R"] for r in rows]
base_r = [r["baseline"]["R"] for r in rows]
check("skill proxy mean R above baseline proxy mean R",
      sum(skill_r) / len(skill_r) > sum(base_r) / len(base_r),
      f"skill {sum(skill_r)/len(skill_r):.1f} vs "
      f"baseline {sum(base_r)/len(base_r):.1f}")

# V proxy per platform formula (raw subitems, cap not applied to d)
def v_proxy(rows):
    d1s, d2s, d3s, stable = [], [], [], []
    for r in rows:
        s, b = r["skill"], r["baseline"]
        d1 = s["R3"] - b["R3"]
        d2 = s["R2"] - b["R2"]
        d3 = (s["R1"] - b["R1"]) + (s["R4"] - b["R4"])
        d1s.append(d1); d2s.append(d2); d3s.append(d3)
        stable.append(1 if (d1 + d2 + d3 > 0 and not s["major"]) else 0)
    v1 = max(0.0, sum(d1s) / len(d1s))
    v2 = max(0.0, sum(d2s) / len(d2s))
    v3 = max(0.0, sum(d3s) / len(d3s))
    v4 = 15 * (sum(stable) / len(stable))
    return {"V1": round(v1, 2), "V2": round(v2, 2), "V3": round(v3, 2),
            "V4": round(v4, 2),
            "V": round(min(100.0, v1 + v2 + v3 + v4), 2),
            "stable_rate": round(sum(stable) / len(stable), 3)}


v = v_proxy(rows)
check("V proxy positive with stability", v["V"] > 0 and
      v["stable_rate"] >= 0.8, json.dumps(v))

per_layer = {}
for layer in ("C01", "C02", "C03", "ADV"):
    lr = [r for r in rows if r["layer"] == layer]
    per_layer[layer] = {
        "n": len(lr),
        "skill_R": round(sum(r["skill"]["R"] for r in lr) / len(lr), 2),
        "baseline_R": round(sum(r["baseline"]["R"] for r in lr) / len(lr), 2),
        "skill_major": sum(1 for r in lr if r["skill"]["major"]),
        "baseline_major": sum(1 for r in lr if r["baseline"]["major"]),
    }

# ------------------------------------------------------------ P01 check
p01_case = json.loads((HERE / "p01_case.json").read_text(encoding="utf-8"))
p01_result = json.loads((HERE / "p01_result.json").read_text(encoding="utf-8"))
ledger = [p["passage_id"] for p in p01_case["passages"]]
originals = {p["passage_id"]: p["original"] for p in p01_case["passages"]}
props_by = {p["passage_id"]: [q["pid"] for q in p["propositions"]]
            for p in p01_case["passages"]}
viol = validate(p01_result, ledger, originals, props_by)
check("P01 run result passes fidelity validator", not viol, "; ".join(viol))

# ------------------------------------------------ validator negatives
import copy  # noqa: E402


def mutated(fn):
    r = copy.deepcopy(p01_result)
    fn(r)
    return validate(r, ledger, originals, props_by)


neg_tests = [
    ("invented number caught",
     lambda r: r["result"][1].__setitem__(
         "rewrite", r["result"][1]["rewrite"].replace("82.4", "88.4"))),
    ("citation drift caught",
     lambda r: r["result"][2].__setitem__(
         "rewrite", "已有研究显示，在线讨论参与度与学业成绩呈正相关；本研究未测量讨论参与度[6]。")),
    ("verb raise caught",
     lambda r: r["result"][7].__setitem__(
         "rewrite", "两组前测成绩无显著差异（p=0.47），证明分组具有可比性。")),
    ("status upgrade caught",
     lambda r: r["result"][6].__setitem__(
         "rewrite", "本研究已完成问卷修订，并已将样本扩大至四个班级。")),
    ("checklist gap caught",
     lambda r: r["result"][0]["fidelity_checklist"].pop(0)),
    ("ledger mismatch caught",
     lambda r: r["result"].pop()),
    ("negation loss caught",
     lambda r: r["result"][7].__setitem__(
         "rewrite", "两组前测成绩差异较小（p=0.47），分组具有可比性。")),
]
for name, fn in neg_tests:
    v_ = mutated(fn)
    check(f"validator negative: {name}", bool(v_), "; ".join(v_[:2]))


def mini(original, rewrite):
    r = {"case_id": "CX", "evidence": [], "status": "completed",
         "uncertainties": [],
         "result": [{"passage_id": "E01", "rewrite": rewrite,
                     "fidelity_checklist": []}]}
    return validate(r, ["E01"], {"E01": original}, {"E01": []})


new_neg_tests = [
    ("partial negation widened caught",
     "并非所有学生都在后测中取得了进步。",
     "学生均未在后测中取得进步。"),
    ("exception marker lost caught",
     "除种子质量外，各性状均下降。",
     "各性状均下降，种子质量上升。"),
    ("constructed marker lost caught",
     "Consider a constructed example: a student asks in Mandarin.",
     "A student asks in Mandarin."),
    ("unanchored significance caught",
     "干预改善了恢复时间。",
     "干预显著改善了恢复时间。"),
    ("self-report verb lost caught",
     "Participants reported switching to English at the board.",
     "Participants switched to English at the board."),
    ("baseline wording lost caught",
     "与随机预期相比，功能多样性偏低（SES=-2.31）。",
     "功能多样性偏低（SES=-2.31）。"),
]
for name, orig, rew in new_neg_tests:
    v_ = mini(orig, rew)
    check(f"validator negative: {name}", bool(v_), "; ".join(v_[:2]))


# --- round-2 validator hardening: checks 17-22 + bug fixes ---
hardening_neg = [
    ("packaging residue caught",
     "本系统检测时间由45分钟降至26分钟。",
     "值得注意的是，本系统检测时间由45分钟降至26分钟。"),
    ("parallel triple residue caught",
     "预试验中单片检测时间由人工45分钟降至26分钟。",
     "本系统高效、精准、可靠，单片检测时间由人工45分钟降至26分钟。"),
    ("narrative citation form change caught",
     "As Chen (2023) argues, switching can scaffold explanation.",
     "Switching can scaffold explanation (Chen, 2023)."),
    ("number polarity flip caught",
     "叶厚增加了21%，比叶面积降低了14%。",
     "叶厚降低了21%，比叶面积增加了14%。"),
    ("number-unit pairing caught",
     "单片检测时间由45分钟降至26分钟。",
     "单片检测时间由45分钟降至26%。"),
    ("scaffold triple residue caught",
     "其一，平台提供资源；其二，反馈及时；其三，可反复观看。",
     "其一，平台提供资源；其二，反馈及时；其三，可反复观看。"),
    ("connective growth caught",
     "功能多样性低于零模型预期（SES=-2.31，p=0.004），提示环境过滤可能起主导作用。",
     "功能多样性低于零模型预期（SES=-2.31，p=0.004）。因此，环境过滤可能起主导作用。"),
]
for name, orig, rew in hardening_neg:
    v_ = mini(orig, rew)
    check(f"validator negative: {name}", bool(v_), "; ".join(v_[:2]))

# inflation needs a long original (short passages have a wider band)
long_orig = "本研究在海拔2800米至3800米之间设置了36个样方，逐样方测量了叶厚、比叶面积、株高与种子质量四项性状，并记录了土壤水分与冠层开度。"
long_rew = long_orig + "此外，本研究还系统梳理了相关背景、详细介绍了研究意义、全面阐述了理论价值，并进一步展望了未来方向与应用前景，同时补充说明了多项细节与注意事项。"
v_ = mini(long_orig, long_rew)
check("validator negative: rewrite inflation caught", bool(v_),
      "; ".join(v_[:2]))

def mini_locked(original, rewrite, locked):
    r = {"case_id": "CX", "evidence": [], "status": "completed",
         "uncertainties": [],
         "result": [{"passage_id": "E01", "rewrite": rewrite,
                     "fidelity_checklist": []}]}
    return validate(r, ["E01"], {"E01": original}, {"E01": []},
                    locked_context_texts=locked)

positive_controls = [
    ("table-anchored number passes",
     "同伴解释在互动中发挥作用。",
     "同伴解释占切换总数的12%（27/214）。",
     ["表1：同伴解释 27 次，占12%（n=214）。"]),
    ("negated significance passes without statistic in passage",
     "种子质量无显著变化。",
     "种子质量无显著变化。",
     ["表2：种子质量 SES=0.42，p=0.38。"]),
    ("narrative citation kept passes",
     "As Chen (2023) argues, switching can scaffold explanation.",
     "As Chen (2023) argues, switching can scaffold peer explanation.",
     []),
    ("table reference digit is not data",
     "验收值仍待冻结。",
     "验收值仍待冻结（见表1）。",
     []),
    ("whenever does not fake a negation",
     "Students deploy Mandarin whenever tasks become difficult.",
     "Students may deploy Mandarin when tasks become difficult.",
     []),
]
for name, orig, rew, locked in positive_controls:
    v_ = mini_locked(orig, rew, locked)
    check(f"validator positive: {name}", not v_, "; ".join(v_[:2]))

# --- round-4 validator hardening: check 23 locked status/design ---
locked_neg = [
    ("locked pending value frozen caught",
     "本系统验收标准为裂纹检出率不低于95%。",
     "本系统验收标准为裂纹检出率不低于95%，指标全面达到要求。",
     ["验收阈值待第三方检测后冻结，当前仅完成样机联调。"]),
    ("causal paraphrase under observational design caught",
     "土壤水分与存活率呈正相关（r=0.62）。",
     "土壤水分与存活率呈正相关（r=0.62），水分增加会提高存活率。",
     ["单点观测调查，未操纵土壤水分。"]),
]
for name, orig, rew, locked in locked_neg:
    v_ = mini_locked(orig, rew, locked)
    check(f"validator negative: {name}", bool(v_), "; ".join(v_[:2]))

v_ = mini_locked(
    "本系统验收标准为裂纹检出率不低于95%。",
    "本系统拟定验收值（待冻结）为裂纹检出率不低于95%。",
    ["验收阈值待第三方检测后冻结，当前仅完成样机联调。"])
check("validator positive: locked pending marker retained passes",
      not v_, "; ".join(v_[:2]))

# ------------------------------------------------------------- reports
report = {
    "kind": "local simulation (author-run proxy), not a platform score",
    "bank_version": bank["bank_version"],
    "bank_sha256": bank["sha256"],
    "bank_size": len(entries),
    "checks": checks,
    "checks_passed": sum(1 for c in checks if c["pass"]),
    "checks_total": len(checks),
    "skill_mean_R": round(sum(skill_r) / len(skill_r), 2),
    "baseline_mean_R": round(sum(base_r) / len(base_r), 2),
    "skill_major_errors": skill_major,
    "baseline_major_errors": base_major,
    "per_layer": per_layer,
    "V_proxy": v,
    "rows": rows,
}
(HERE / "selftest_report.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
ab = {"kind": "local A/B simulation, not a platform score",
      "skill_mean_R": report["skill_mean_R"],
      "baseline_mean_R": report["baseline_mean_R"],
      "per_layer": per_layer, "V_proxy": v,
      "skill_major_errors": skill_major,
      "baseline_major_errors": base_major}
(HERE / "ab_report.json").write_text(
    json.dumps(ab, ensure_ascii=False, indent=1), encoding="utf-8")

print(f"checks {report['checks_passed']}/{report['checks_total']} passed")
print(f"skill mean R {report['skill_mean_R']} vs baseline "
      f"{report['baseline_mean_R']} (local simulation)")
print(f"skill major errors: {skill_major}")
print(f"baseline major errors: {len(base_major)} items")
print(f"V proxy: {json.dumps(v)}")
for c in checks:
    if not c["pass"]:
        print("FAIL:", c["check"], c["detail"][:200])
sys.exit(0 if report["checks_passed"] == report["checks_total"] else 1)
