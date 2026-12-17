---
name: fidelity-rewrite
description: Rewrites editor-flagged passages (E01–E08) of a scientific manuscript so AI-style wording is genuinely improved while every fact, condition, citation placement, evidence relation and claim strength is preserved. Builds a per-passage proposition ledger before rewriting, applies a typed rewrite-action library (split, reorder, compress, concretize, calibrate verbs downward only), then proves fidelity with a proposition-by-proposition checklist, a mechanical validator pass and an adversarial flip check. Edits only the numbered passages; unnumbered text is read-only context. Delivers drop-in replacement text per passage plus the fidelity checklist under the unified fields case_id, result, evidence, status, uncertainties.
---

# Fidelity Rewrite （保真改写）

Use this skill when an editor has already circled the passages of a
scientific manuscript that need work (numbered targets E01–E08, yellow
highlights) and the task is to hand back replacement text that reads
genuinely better — not a verdict on whether to edit, and not a
synonym swap.

The core discipline of this skill: **fidelity is the constraint,
improvement is the objective inside that constraint.** Arbitration
order when the two conflict: (1) no proposition may be lost, added,
reversed or upgraded; (2) the locked scope may not be crossed;
(3) only then maximize clarity. A rewrite that reads beautifully but
moves a citation, drops an exception, or turns a plan into a result
has failed, however fluent it is. When two candidate rewrites both
improve the passage, choose the one closer to the original wording —
stability across passages beats brilliance in one.

## Inputs to read first

1. The full manuscript (Word body, tables, native comments). Numbered
   passages (E01–E08 in fixed cases, E01–E09 in the public case) are
   the only editable text; yellow highlights pinpoint the expressions
   the editor wants addressed inside each passage. Unnumbered
   paragraphs are read-only context: read them to understand claims,
   never edit them, never quote them as replacement text.
2. Per-case instructions (`input.json` and case notes): genre, the
   editing target of each numbered passage, author requirements,
   locked spans, terminology or study-design notes.
3. Any terminology list or design notes supplied with the case. Study
   design (observational, experimental, feasibility plan, discourse
   analysis) decides what claim strength the text is entitled to.

### How to read the Word targets (do this before rewriting)

- Read the `.docx` in document order: body paragraphs first, then
  tables cell by cell, then native comments. Record every paragraph's
  section heading and order index so any quote can be located again
  as "section + paragraph". Table cells are propositions too: a
  table number carries a role (result, proposed threshold, sample
  size, share) and a status (measured, proposed, pending); record
  both in the scope ledger, because a passage's fuzzy magnitude is
  anchored — or exposed as unanchored — by its table.
- A numbered passage is the paragraph (or highlighted span set)
  carrying an E-number. Copy each passage ID exactly as supplied
  (`E01`…`E08`); never renumber, merge or split passages. If one
  E-number covers several highlighted spans in one paragraph, they
  form one passage and get one replacement text.
- Highlights inside a passage mark the editor's focal expressions.
  The whole passage may be reworded for cohesion, but every
  highlighted expression must be visibly addressed: removed,
  replaced, or deliberately kept with a stated reason.
- Read comments attached to or near a passage: an author lock or a
  "keep this number/term" note governs that passage.
- Build the **scope ledger** before rewriting: one row per E-number
  with its location, its highlighted targets, and the locked context
  around it. The ledger is the checklist for final delivery: output
  passage IDs must match it exactly, each once, none missing.

### Per-case configuration (set once, then rewrite)

Configure only these inputs per case; the rewrite rules never change:

- `genre`: feasibility report / empirical paper / discourse-analysis
  paper / other — decides which proposition types are decisive
  (work status and acceptance conditions for feasibility reports;
  effect directions, exceptions and baselines for empirical papers;
  attribution and evidence-type distinctions for discourse papers).
- `language`: `zh` or `en`. C03-type cases are processed entirely in
  English, including the checklist prose for that case.
- `locked_scope`: the unnumbered paragraphs and any author-locked
  spans; treated as read-only context.
- `author_requirements`: stated editing targets per passage,
  terminology that must not change, tone constraints.
- `design_notes`: study design, sample/setting limits, definitions.

Never invent facts, numbers, citations or study activities. Never
edit text outside the numbered passages. Never "improve" a passage
by strengthening its claim.

## Per-passage protocol

Run these seven steps for every numbered passage, in ledger order,
and cover every passage exactly once. Steps 2–5 work on the passage
together with its locked context; steps 6–7 verify before delivery.

### Step 1 — Lock the scope

- Confirm the passage boundary: the replacement text must be
  pasteable over exactly this passage and nothing else. Cohesion
  adjustments (connectives, pronoun reference, sentence joins) stay
  inside the passage; if a needed connective would have to change a
  locked sentence, choose wording that works with the locked text
  as it stands and record the constraint in `uncertainties`.
- Note the passage's function in its section (states a plan, reports
  a result, interprets, limits) — the rewrite must keep that
  function. A results sentence must not come back as an
  interpretation, and vice versa.

### Step 2 — Build the proposition ledger （命题台账）

Before touching wording, list every proposition in the passage that
must survive the rewrite. A proposition is the smallest claim-bearing
unit: one fact, one condition, one direction, one attribution. For
each, record an ID (`E03-P1`, `E03-P2`, …), its type, and the
verbatim span that carries it. The types map one-to-one onto the
fidelity rubric:

Factual / technical propositions (R1):
- **Status & object**: what stage the work is at (concept, planned,
  under way, completed, to be validated) and what object it concerns.
- **Data & baseline**: every number, interval, comparison base,
  reference group, and the direction of each comparison.
- **Terms & definitions**: defined terms, category boundaries, what
  counts as what.
- **Method steps & direction**: procedural order, inclusion before
  measurement, cause-side vs effect-side placement.

Evidence / claim propositions (R2):
- **Citation & attribution**: each citation marker and the exact
  claim it supports; who reported what.
- **Premises & negation scope**: shared assumptions, conditions, and
  what exactly is negated ("未观察到 X" negates the observation of X,
  not X's existence).
- **Evidence-type distinction**: whether a statement is an
  observation, an interpretation, a plan, or a constructed example —
  four different epistemic statuses that must not blur.
- **Claim strength & scope**: the verb's rung on the strength ladder
  and the population/setting the claim covers, including every
  exception that limits it.

Two ledger rules do most of the protective work:

- **Exceptions are propositions.** A clause like "除种子质量外"
  (except seed mass) or "except in the second cohort" gets its own
  ledger row, tied to the claim it limits. Exceptions are the first
  thing fluent rewrites drop; the ledger makes dropping one visible.
- **Tense and modality are propositions.** "拟于第二年开展" (planned)
  vs "已完成" (done), "may reflect" vs "reflects" — record the
  status wording as part of the proposition, not as decoration.

If a highlighted expression carries no proposition at all (pure
packaging), record that too: `E03-P0: no proposition — empty
transition`. The rewrite may then remove it freely, and the
checklist shows why.

### Step 3 — Diagnose the AI-style problem

Name, per highlighted target, which problem the editor circled.
Diagnosis decides which rewrite actions are licensed; an
undiagnosed passage gets no rewrite beyond minimal repair.

| Problem (Chinese academic forms) | What it looks like | Licensed actions |
|---|---|---|
| 空过渡 empty transition | 值得注意的是 / 需要指出的是 / 综上所述 followed by restatement | delete the marker; let the content sentence stand |
| 趋势重报 trend restatement | the same trend stated twice, second time in formal dress | keep the version carrying data/direction; compress the other into it |
| 机械骨架 mechanical scaffolding | 其一…其二… / 首先…其次… whose items are not steps or arms | dissolve the scaffold into flowing sentences; keep every item's claim |
| 抽象表态 abstract stance | 具有重要意义 / 提供了新的思路 with no criterion | concretize to the specific proposition the passage actually supports, or cut if none exists |
| 拔高 inflation | booster verbs/adverbs above the evidence ceiling （证明/导致 on observational data; 显著 with no number) | lower the verb on the ladder; anchor or remove the magnitude word |
| 对冲堆叠 hedge stack | 可能…或许…在一定程度上… on a plainly supported claim | thin to the one hedge the evidence needs |
| 模糊量级 fuzzy magnitude | 大幅/明显改善 with no number, interval or baseline nearby | attach the number/baseline already in the passage or its locked context; never invent one |
| 同义轮换 synonym churn | the same defined term renamed mid-passage （检测系统→监测装置） | restore the canonical term everywhere (one term, one name) |
| 状态模糊 status blur | planned and completed work in one undifferentiated clause | split the clause so each part carries its true status |
| 归因漂移 attribution drift | a citation marker sitting between two claims, or a reporting verb that upgrades self-report to observation | re-anchor the marker to its claim clause; restore the correct reporting verb |
| 平行三段 parallel cliché | three stacked adjectives or value nouns with no criterion （高效、精准、可靠； 理论意义和实践价值； crucial, significant and meaningful) | dismantle the triple: keep only the member the passage's data support, stated as that datum; cut the rest and record the cut |
| 衔接堆叠 connective stack | Moreover, furthermore, in addition… or 因此/同时/此外 chaining sentences whose relation is already in the verbs | connective subtraction: one connective per real relation, none where the verb already carries it |
| 句长失衡 rhythm imbalance | one sentence carrying three or more claims, or a run of telegraphic fragments with no subject continuity | split at claim boundaries (target ≤60 CJK chars / ≤30 EN words per sentence); merge fragments that share a topic noun |
| 体裁语气错位 genre-register mismatch | feasibility text in results voice, results in plan voice, self-report summarized with sequence verbs | re-voice to the genre table below; register is part of claim strength |
| 表格锚点缺失 table anchor missing | a fuzzy magnitude in the passage while a table quantifies the same claim | anchor the magnitude to the table number in the same clause and cite the table cell in `evidence`; table numbers are locked-context propositions |

Distinguish **invalid repetition** from **necessary recurrence**:
a method step repeated because the procedure requires it, an
exception restated because a second claim needs the same limit, a
boundary repeated in the conclusion — these carry propositions and
stay. Repetition is invalid only when the second occurrence adds no
proposition, no limit and no navigation the reader needs.

**The already-clear exception.** If a circled passage already states
its route and status directly (the C01 E01 pattern: the passage
already says what will be done and that it has not started), the
correct delivery is to keep it verbatim — or make only an equivalent
light edit — and state the reason in the checklist ("passage already
carries its propositions directly; no packaging present"). Keeping
is a positive outcome here, not a failure to edit. Do not manufacture
changes to look busy; gratuitous rewording of a clear passage risks
propositions for zero gain.

### Step 4 — Rewrite with the action library

Apply only actions licensed by the Step 3 diagnosis. Every action
is constrained by the ledger: after the action, each ledger
proposition must still be statable from the new text.

- **Split** （拆句）: one overloaded sentence carrying two claims
  becomes two sentences, each claim with its own qualifiers and its
  own citation marker. Splitting must not separate a claim from its
  exception or its negation.
- **Reorder** （重排）: move information given→new, condition before
  claim, exception next to the claim it limits. Reordering inside
  the passage is free; moving a proposition across a passage
  boundary is not. Fluency rules that keep reordering from
  reading as a list of fragments: put the number immediately
  after the claim it quantifies ("株高下降12%" not "株高呈下降
  趋势，降幅为12%"); one claim per sentence, but join two
  short same-topic sentences with the real relation （对比/并列）
  instead of leaving telegraphic fragments; keep the passage's
  topic noun as sentence subject across sentences so reference
  stays trackable; match the genre's register — feasibility
  reports keep plan verbs and stage nouns, empirical papers
  keep past-tense results wording and present-tense
  interpretation wording, discourse papers keep reporting
  verbs for accounts and sequence verbs for records. A rewrite
  that is faithful but reads as chopped notes loses the
  fluency half of R3; a rewrite that smooths by merging a
  claim with its exception loses fidelity. The test: read the
  replacement aloud in sequence — every sentence must follow
  from the previous one without the reader re-supplying a
  subject, a baseline, or a condition.
- **Compress** （压缩）: merge a restatement into the sentence that
  carries the data. Compression deletes words, never propositions:
  if the "redundant" sentence contains a limit, a baseline or an
  exception the other lacks, it is not redundant — merge the limit
  in, then compress.
- **Concretize** （落具体）: replace an abstract stance ("具有重要
  意义") with the specific proposition the passage supports ("使
  叶片裂纹的检出提前到可维修阶段"), using only content already in
  the passage or its locked context. If no supporting proposition
  exists, cut the stance and record the cut. A concretized
  sentence derived from a passage proposition (e.g. turning a
  stage-gate condition into "工期安排取决于各阶段验收结果")
  must name its source proposition in the checklist row —
  derivation is allowed, invention is not, and the row is where
  the difference is shown. Concretization targets abstract
  *words*, not just stance sentences: 效能/水平/机制/作用
  (effectiveness / level / mechanism / role) each need the
  passage's own concrete carrier — the measured quantity, the
  named process, the counted category. Tables count as locked
  context for this purpose: when a table quantifies the claim
  (a time, a share, an effect size), the concretized sentence
  carries that number with its unit and baseline in the same
  clause, and the checklist row cites the table cell. A number
  imported from a table keeps its table role — a proposed
  acceptance value stays proposed, a sample size stays a sample
  size — and never migrates into a results claim.
- **Dismantle parallelism** （拆平行套式）: a triple of adjectives
  or value nouns （高效、精准、可靠； 理论意义和实践价值；
  crucial and significant role) is packaging unless each member
  is separately anchored. Test each member against the ledger:
  a member with a supporting proposition becomes that
  proposition stated plainly; a member without one is cut and
  the cut recorded in the P0 row. Never replace one triple with
  another triple, and never keep the triple while adding data
  after it — the data replace the adjectives, in the same
  clause ("单片检测时间由45分钟降至26分钟", not "高效精准可靠，
  时间降至26分钟").
- **Preserve true-step sequence** （真步骤保序）: dissolving a
  scaffold is licensed only when its items are not steps. When
  the items *are* steps (a procedure, a pipeline, stage gates),
  the sequence itself is a proposition: rewrite as one flowing
  sentence with an explicit sequence carrier （依次为 / 先…再… /
  in sequence) and keep every dependency ("建模结果为试验输入")
  attached to its step. A comma inventory of step names in the
  right order is not enough — order that exists only as list
  position reads as a catalogue, not a procedure, and loses
  both fidelity clarity and fluency.
- **Sentence rhythm** （句长节奏）: one claim per sentence, with
  the number inside the clause it quantifies. Split any
  sentence carrying three or more claims or running past
  roughly 60 CJK characters / 30 English words; merge
  telegraphic fragments that share the topic noun with the
  real relation between them. Alternate length deliberately:
  a results sentence with its statistics may run long, the
  interpretation sentence after it stays short. Read the
  passage aloud in sequence (Step 4 fluency test): a passage
  whose sentences all run the same length, or whose subjects
  keep changing, fails the test even when every proposition
  survives.
- **Connective subtraction** （衔接减法）: count the connectives
  before and after. The rewrite may not contain more
  connectives （因此/然而/此外/同时； moreover/furthermore/
  therefore/however) than the original, and each surviving
  connective must name a relation the original asserts.
  Adding 因此/therefore between a result and its
  interpretation manufactures an inference the text did not
  make; when the original links them with a claim verb
  （提示/表明； suggest/show), keep the verb and drop the
  connective. Stacked openers (Moreover, furthermore, in
  addition) collapse to zero unless the passage genuinely
  enumerates.
- **Number-role lock** （数字角色锁定）: every number keeps its
  unit, its baseline and its direction verb in the same
  clause ("叶厚增加了21%" — number, unit and 增加 travel
  together). Moving a number away from its claim, swapping
  its unit, or letting a neighbouring clause's direction verb
  govern it are fidelity errors even when the digits survive.
  Table and figure reference digits （表1 / Table 2) are
  locators, not data, and may be added as citations.
- **Inflation guard** （膨胀守卫）: the replacement should land
  between roughly 0.5× and 1.2× the original length. Longer
  rewrites are licensed only by a scope import or a table
  anchor, each cited in the checklist; otherwise compress.
  Shorter than 0.4× almost always means a proposition was
  compressed away — recheck the ledger before delivering.
- **Import scope bounds** （范围回填）: when a passage's claim is
  wider than the study the locked context describes (single
  site, excluded subgroup, one semester, two seminars), pull
  the bound from the locked context into the replacement text
  ("在本研究样本中…", "in this single-hospital trial…") and
  cite the locked span in `evidence`. This narrows the claim
  to what the study supports; it never widens it, and it never
  imports a bound the locked context does not state.
- **Calibrate verbs — downward only** （动词校准）: place the claim
  verb on the ladder 证明 → 证实 → 表明 → 提示 → 可能提示 (English:
  prove → demonstrate → show → suggest → may suggest). A rewrite may
  keep the rung or lower it to match the design's evidence ceiling;
  it may never raise it. Observational, single-site or
  correlational evidence caps at 提示/可能提示 (suggest / may
  suggest). Causal verbs （导致/决定； cause/determine) require a
  causal design stated in the text; otherwise rewrite to the
  association wording the evidence supports, keeping numbers and
  scope. Importance wording riding on the claim （关键因素 / 主要
  原因； key factor / main driver) is itself a proposition: keep it
  only when anchored by data in the passage or locked context (an
  effect size, a comparison against other factors); when the
  downgrade drops it, record the drop in the checklist P0 row with
  the reason — never let importance wording vanish silently, and
  never keep it unanchored to soften a downgrade. Relative
  ranking is also a proposition: when the original ranks one
  factor above others （关联最强 / 主导 / strongest), downgrading
  softens the causal force, not the ranking — "提示环境过滤可能
  起主导作用" keeps both the hedge and the rank, while "可能受
  环境过滤影响" silently demotes a ranked claim to an unranked
  one. Observational comparisons take comparative wording, not
  change wording: "风险较低23%" (23% lower risk) for a cohort
  contrast, reserving "降低/提高" (reduced/increased) for
  designs that actually intervened.
- **Thin hedges** （薄对冲）: keep exactly the hedge the evidence
  needs; delete stacked duplicates. Thinning never removes the last
  hedge on a bounded claim, and never touches hedges that encode
  the claim's scope limit.
- **Anchor magnitudes** （量级锚定）: 大幅/显著/明显 (substantial/
  significant/marked) survives only attached to its number,
  interval or named baseline from the text. Unanchored, it is
  deleted or replaced by the plain comparison the data state.
  Statistical wording is stricter: 显著 / significant* in a
  results claim is a statistical term and survives only with
  its statistic in the passage (p-value, confidence interval,
  SES, effect size). With no statistic anywhere in the passage
  or locked context, drop the statistical word to the plain
  direction the text supports and record the drop — never
  invent a p-value to rescue it, and never keep "significant"
  as a synonym for "important".
- **Repair transitions** （衔接修复）: replace empty transitions
  with the real logical relation (contrast, consequence, condition)
  when one exists; otherwise delete. New connectives must not
  introduce a logical relation the original does not claim — adding
  因此 (therefore) to two merely adjacent findings creates a causal
  claim and is forbidden unless the original asserts it.
- **Lock terminology** （术语锁定）: defined terms keep their
  canonical form in every sentence. Synonym variation of a defined
  term is an error, not elegance. Ordinary (undefined) nouns may
  vary only where reference stays unambiguous.
- **Anchor citations** （引文锚定）: a citation marker stays with
  the clause it supports. If the host sentence is split, the marker
  follows its claim clause; if two claims share one marker in the
  original, the rewrite keeps them in one sentence or repeats the
  marker on both — it never lets a marker drift onto a neighboring
  claim, and never drops one.
- **Preserve negation** （保否定）: the negated element and its
  scope survive verbatim in force. "未显示额外获益" (showed no
  additional benefit) must not become "获益不明显" (benefit was
  unclear) — absence of evidence and evidence of absence stay
  distinct. Partial negation is scope, not style: "并非所有学生
  都进步" (not all students improved) must never widen into
  "学生没有进步" (students did not improve); keep the partial
  marker （并非所有 / 不是全部 / not all) and any proportion that
  quantifies it. The mirror error is just as serious: a
  non-significant result (p=0.08) licenses only "未检出显著
  差异" (no significant difference was detected), never "没有
  影响" (there is no effect) as an established fact — when the
  original's own inference verb overstates its statistic,
  downgrade the inference to match the statistic and record the
  calibration in the checklist; do not preserve an overstatement
  in the name of fidelity, and never strengthen one.
- **Foreground exceptions** （例外前置）: an exception clause stays
  adjacent to the claim it limits, in the same sentence or the
  immediately following one. Never move an exception into a later
  sentence where it reads as an afterthought, and never merge an
  excepted item into the general claim.
- **Hold status tense** （状态保真）: planned stays planned
  （拟/计划/预期； planned/proposed/will be tested), completed stays
  completed. In feasibility text, acceptance values that are "待
  冻结" (to be fixed) must not come back as fixed thresholds;
  validation that is "拟验证" must not come back as validated.
- **Keep evidence types apart** （证据类型隔离）: observations stay
  observations, interpretations keep their interpretive verbs
  （提示/可能反映； suggest/may reflect), plans keep plan verbs,
  constructed examples stay marked as examples ("例如，构造如下
  情景…" / "consider a constructed case…"). Upgrading any type
  into a stronger one is a major error (Step 7).

Genre tone tables （体裁语气对照； apply the row for the case genre):

Feasibility report （可行性报告）:

| Passage function | Voice | Never |
|---|---|---|
| Route / concept | 采用…路线 / 方案为… (states the concept) | results verbs （已实现/达到） for unbuilt work |
| Progress | 已完成… / 拟于…开展 (each part its own status) | one clause mixing done and planned |
| Acceptance | 拟定目标 / 待冻结 / 待…后确定 | 验收标准为… before freezing |
| Expected performance | 预期…可达 / 拟验证 | bare 可达/达到 as achieved fact |
| Risk | 未显示…并不意味着…已解决 | 未显示 rewritten as 已解决/可靠 |

Empirical paper （期刊实证论文）:

| Passage function | Voice | Never |
|---|---|---|
| Results | past-tense direction + number + statistic in one clause | 证明/决定 on observational data |
| Null comparison | 低于/高于零模型预期（SES=…, p=…) | baseline dropped for fluency |
| Interpretation | 提示…可能… (ranking kept, force hedged) | 因此 bridging result to mechanism |
| Exception | 除…外 adjacent to its claim | exception merged into the general trend |
| Conclusion | scope-bound （在本研究…中） | unbounded 机制/规律 claims |

English discourse-analysis paper (C03-type):

| Passage function | Voice | Never |
|---|---|---|
| Self-report | reported / described / stated | switched / used (observed-behavior verbs) |
| Recorded sequence | in the recordings / turns followed… | reported (for sequence data) |
| Constructed example | a constructed example / hypothetical | present-tense narration as data |
| Framework citation | As X (year) argues… on its own claim | attribution drifting to own results |
| Generalization | in these two seminars… | generally / whenever / students (unbounded) |

English-track rules (C03-type cases; apply in addition):

- **Self-report vs interaction sequence**: what participants *said*
  about their behavior (reported/described/stated) and what the
  recorded interaction *showed* (occurred/sequence shows) are
  different evidence types. Keep the reporting verbs distinct;
  never rewrite "participants reported switching to English when…"
  as "participants switched to English when…" — the first is
  self-report, the second claims observed behavior.
- **Constructed examples**: examples the authors constructed to
  illustrate a category stay explicitly constructed ("a constructed
  example", "hypothetical"). Dropping the marker turns an
  illustration into data.
- **Citation attribution**: keep author–claim pairing exact ("As
  Chen (2023) argues" must not drift to the next sentence's claim);
  when splitting, repeat the attribution rather than stranding it.
- **Scope of generalization**: limits like "in these two seminars"
  or "among first-year students" are propositions; an English
  rewrite that drops them for fluency has widened the claim and
  fails fidelity.
- English verb ladder: prove → demonstrate → show/indicate →
  suggest → may suggest / is consistent with. "Significant" in
  English statistical prose is a technical term: keep it only with
  its test/interval; never use it as a synonym for "important".

### Step 5 — Build the fidelity checklist （保真核对表）

For every ledger proposition, one checklist row:

- `proposition_id` (from Step 2)
- `type` (R1/R2 subtype, e.g. `data & baseline`, `citation &
  attribution`)
- `original_span`: verbatim quote from the passage
- `rewrite_span`: verbatim quote from the replacement text that now
  carries the proposition (or `—` with status `needs_review`)
- `status`: `preserved` (same wording or trivially equivalent),
  `equivalent` (reworded, same proposition — say what changed),
  `needs_review` (cannot be carried without information the text
  does not give; flag, never fabricate)
- `rubric_ref`: the rubric subitem the row evidences (e.g. `R1.2`,
  `R2.4`)

Also one row per circled target that carried no proposition,
recording the diagnosis and the action taken (e.g. `P0: empty
transition 值得注意的是 — deleted; no proposition lost`). The
checklist is the delivery's proof: a proposition with no row is a
missing proposition, and a row claiming `preserved` whose
`rewrite_span` does not in fact state it is a false claim — Step 7
exists to catch both.

### Step 6 — Mechanical validation

Run the package validator (`selftest/fidelity_validator.py`) over
the case output when it is available; otherwise apply the same
checks by hand. The validator reports locatable facts only:

1. Output passage IDs equal the scope ledger exactly (each once).
2. Every number in a replacement text appears in that passage's
   original or in its locked context (tables included; numbers
   may be dropped only when their proposition is recorded as
   merged, never invented; passage ID and table/figure reference
   digits do not count as data).
3. Citation markers: the multiset per passage is preserved, and
   each marker's host sentence in the rewrite shares content with
   its original host sentence (no drift onto another claim).
4. Negation parity: passages whose original negates a claim still
   negate the same element.
5. Verb ceiling: no claim verb in the rewrite sits above the
   original's rung on the ladder (Chinese and English ladders).
6. Status parity: planned/completed status markers are neither
   added nor removed in force.
7. Terminology: canonical terms from the case term list appear in
   canonical form; known synonym variants of defined terms are
   absent.
8. Locked text: any locked paragraph echoed in the output is
   byte-identical to the input.
9. Checklist coverage: every ledger proposition ID has exactly one
   checklist row; every `preserved`/`equivalent` row quotes a span
   that is a verbatim substring of the replacement text.
10. Outer fields `case_id`, `result`, `evidence`, `status`,
    `uncertainties` are present and well-formed.
11. Partial-negation parity: a "not all" scope （并非所有） survives
    as partial negation, never widened into a total negation.
12. Exception presence: an exception marker （除…外 / except)
    still marks the exception.
13. Constructed-example marker （构造示例 / constructed example)
    survives; dropping it turns illustration into data.
14. Significance anchoring: 显著 / significant* needs a statistic
    (p-value, CI, SES, effect size) in the passage.
15. Self-report parity: participant reporting verbs survive as
    reporting verbs (no upgrade to observed behavior).
16. Baseline wording: null-model / random-expectation phrasing
    survives attached to its comparison.
17. Packaging residue: circled packaging phrases （值得注意的是 /
    综上所述 / 具有重要意义 / parallel triples such as
    高效精准可靠 / it is worth noting) do not survive in the
    rewrite (kept-as-is passages exempt).
18. Citation count by form: bracket, parenthetical and
    narrative Author (Year) citations are conserved separately;
    a narrative citation converted to parenthetical form has
    moved, however tidy it looks.
19. Number-role consistency: each number keeps its unit pairing
    and its clause-level direction polarity; table/figure
    reference digits are locators, not data.
20. Inflation band: rewrite length stays inside the safe ratio
    band for the passage length (scope imports on short
    passages remain inside it).
21. Scaffold residue: no full 其一/其二/其三 or 首先/其次/最后
    triple survives unaddressed.
22. Connective density and rhythm: connective count does not
    exceed the original's, and no sentence breaches the rhythm
    ceiling.
23. Locked-context status and design ceiling: a value the locked
    context marks pending （待冻结/尚未/待验证） is not stated as a
    fixed standard or achieved result without a pending marker,
    and causal paraphrases （会提高/决定因素） do not appear under
    an observational locked design （未操纵/横断面/未设干预）.

Numbers and statistics anchored in locked context (tables,
locked paragraphs) are legitimate when the checklist cites the
source cell or span; the validator accepts them via its
locked-context input. Negated significance wording （无显著差异 /
no significant difference) is a finding negation, not an
unanchored magnitude claim.

A validator failure sends that passage back to Step 4. Fix the
rewrite, never argue with the check.

### Step 7 — Adversarial flip check

Work in reverse passage order (last passage first) to cancel
position bias. For each passage, argue the hostile reading:
*"this rewrite lost, added, reversed or upgraded a proposition."*
Test the six major-error patterns one by one against the ledger:

1. A key datum, study activity, object, method or citation was
   added or altered.
2. A plan, constructed example or interpretation now reads as
   completed research.
3. A core comparison direction was reversed.
4. A descriptive relation now reads as causal.
5. A citation now supports a different claim.
6. A bounded finding now reads as a general conclusion (scope
   limit or exception dropped).

If the hostile reading survives on quoted text, the passage fails:
roll back to a safer rewrite (minimal edit, or keep-as-is with
reason) and redo Steps 5–7 for that passage. Also argue the second
hostile reading — *"this rewrite changed nothing that matters"* —
against the Step 3 diagnosis: if the circled problem is still
present in the replacement text, the passage is not done. A passage
passes only when both hostile readings fail. Record the flip-check
outcome per passage in the run record.

## Output contract

Write `/app/output/result.json` with the unified outer fields
`case_id`, `result`, `evidence`, `status`, `uncertainties`:

- `case_id`: the fixed case identifier (`C01`, `C02`, `C03`).
- `result`: one entry per numbered passage, each with:
  - `passage_id`: `E01`…`E08`, copied exactly
  - `original_text`: the passage verbatim as supplied
  - `diagnosis`: the Step 3 problem(s) named per highlighted target
  - `rewrite`: the drop-in replacement text for exactly this
    passage (for the already-clear exception: the original text,
    with `kept_as_is: true` and the reason in `diagnosis`)
  - `fidelity_checklist`: the Step 5 rows for this passage
  - `evidence`: quoted spans with locations (also mirrored in the
    outer `evidence` field)
  - `uncertainties`: passage-level gaps or constraints
- `evidence`: all quoted source spans with file/paragraph locations,
  including the locked-context spans any proposition relied on.
- `status`: `completed`, `partial`, or `failed` with the reason.
- `uncertainties`: anything that could not be verified from the
  given materials (missing context, conflicting notes, a proposition
  that could not be carried without new information).

Also give the same replacements and checklists as the natural main
response (per passage: replacement text, then its checklist), so an
editor can paste without opening the JSON. Cover every passage in
the ledger; a missing passage is a failed deliverable. If material
for a passage is unreadable, still emit its entry with the original
text as the replacement, `kept_as_is: true`, and the gap recorded —
never fabricate a rewrite of text you could not read.

Before delivering, reconcile output against the scope ledger:
passage ID sets must match exactly. Fix mismatches in the output,
never deliver a partial set.

## Loading, dependencies, and run record (reproducibility)

- **Loading**: install this package so its entry `SKILL.md` is the
  skill entry point (on the evaluation harness it is mounted as the
  weekly skill). Load `examples/worked-examples.md` only as
  reference illustrations, never as case input.
- **Dependencies**: none beyond the host agent's document reading.
  No network access is required or used. The scripts in `selftest/`
  use only the Python standard library.
- **Run record**: for each case run, record the case ID, input file
  names as supplied, the passage count from the scope ledger, the
  model/version and any sampling or seed settings the harness
  exposes, the run timestamp, the validator outcome, and the
  flip-check outcome per passage. Link the record to the output by
  `case_id`. The public-case run record (M02) follows the same
  fields: actual input, configuration, process record, output,
  evidence, gaps and status.
- **Completion states** (official outer-field semantics:
  成功 / 部分完成 / 无法判断 / 失败）: `completed` （成功） = every
  ledger passage rewritten (or kept under the already-clear
  exception) with a full checklist and passing validation;
  `partial` （部分完成） = every passage delivered but at least one
  proposition is `needs_review` or one passage relied on
  incomplete context (named in `uncertainties`); `cannot_judge`
  （无法判断） = material needed to decide a passage's fidelity is
  missing or conflicting (emit the passage as keep-as-is, name
  the missing material and its impact, never fabricate);
  `failed` （失败） = the manuscript or passage numbering could
  not be read at all (state the reason; still emit the outer
  fields with an empty `result`). Material missing on the
  organizer's side is recorded as a gap, never silently treated
  as the contestant's missing output.
- **Abnormal inputs**: unreadable passage → keep-as-is entry with
  the gap recorded; conflicting author instructions → the more
  restrictive lock wins, record the conflict; missing design notes
  → calibrate verbs from in-text qualifiers only and record the
  missing input; a highlighted target outside any numbered passage
  → treat as locked context, record it, do not edit. In every
  abnormal case the scope rule and the checklist rule still hold.

## Severe-error guardrails (check before delivering)

1. No number, datum, study activity, object, method or citation
   appears in any replacement that is not in the original passage
   or its locked context.
2. No plan, constructed example or interpretation is rewritten as
   completed research; no status tense changes in force.
3. No comparison direction is reversed; no descriptive relation
   gains causal wording; no claim verb rises on the ladder.
4. No citation marker supports a different claim than in the
   original; none is dropped.
5. No scope limit, condition or exception is dropped, weakened or
   moved away from the claim it limits.
6. No locked (unnumbered) text is edited, and no replacement text
   reaches outside its passage.
7. Every ledger proposition has a checklist row whose quoted
   rewrite span actually states it; every circled target is
   addressed or explicitly kept with a reason.
8. The mechanical validator (or its manual equivalent) passes, and
   both hostile readings in the flip check fail for every passage.
   A passage that cannot pass is delivered as keep-as-is with the
   reason recorded — a safe non-edit beats a fluent fidelity error.

## Worked micro-examples

See `examples/worked-examples.md` for synthetic worked cases: a
feasibility passage with status split and an already-clear keep, an
ecology passage with trend compression that preserves the seed-mass
exception and the null-model baseline, an English passage keeping
self-report distinct from interaction sequence, a causal-upgrade
trap defused by verb calibration, a citation-drift trap repaired by
re-anchoring, a hedge stack thinned without losing the boundary,
and R3-focused pairs showing parallel-triple dismantling, true-step
sequence preservation, concretization from the study's own data,
connective subtraction, table-anchored English concretization, and
feasibility-register voicing — each with a weak rewrite beside the
patched one. The trap bank, fidelity validator and local A/B
harness live in `selftest/`.

## Reuse notes

- The proposition-ledger method is domain-independent: swap the
  diagnosis table's surface forms for another field's packaging
  habits and the same seven steps apply to legal, technical or
  grant writing.
- Configure per case only the inputs: manuscript, passage ledger,
  genre, language, locked scope, author requirements, design
  notes. The fidelity rules do not change between cases.
