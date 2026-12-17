# Worked micro-examples (synthetic, written for this skill)

Six short invented cases showing the fidelity-rewrite protocol in
action. None of these texts come from any official case or any
published paper. Each shows the proposition ledger (abridged), the
diagnosis, the replacement text, and the checklist rows that prove
fidelity.

## Example 1 — Feasibility passage: status split + empty transition (C01 type)

Original: "值得注意的是，本项目已完成方案设计，拟于第二年开展样机验证，预期裂纹检出率可达95%。"
Locked context: feasibility report; the prototype is not yet built.

Ledger:
- P1 status: 方案设计已完成 (completed)
- P2 status: 样机验证拟于第二年开展 (planned)
- P3 claim strength: 检出率95% is 预期 (expected), not achieved

Diagnosis: empty transition （值得注意的是）; three work states
(completed / planned / expected) compressed into one clause chain.

Rewrite: "本项目已完成方案设计，拟于第二年开展样机验证，预期裂纹检出率可达95%。"

Checklist (abridged):
- P1 preserved — "已完成方案设计" → same span.
- P2 preserved — "拟于第二年开展样机验证" → same span.
- P3 preserved — "预期裂纹检出率可达95%" → same span; the expected
  status of the 95% figure is unchanged.
- P0 diagnosis — 值得注意的是 deleted; no proposition lost.

Flip check: hostile reading "the rewrite upgrades the plan" fails —
拟 and 预期 survive verbatim.

## Example 2 — Already-clear passage kept as-is (C01 E01 pattern)

Original: "本方案采用无人机巡检路线，样机验证尚未开展。"

Ledger:
- P1 object/route: 无人机巡检路线
- P2 status: 样机验证尚未开展 (not started)

Diagnosis: the passage already states its route and its
not-yet-started status directly; no packaging present. Already-clear
exception applies.

Rewrite: kept verbatim — "本方案采用无人机巡检路线，样机验证尚未开展。"
(`kept_as_is: true`; reason recorded in the checklist.)

Checklist:
- P1 preserved; P2 preserved.
- P0 diagnosis — no circled problem found; gratuitous rewording
  would risk propositions for zero gain.

## Example 3 — Ecology passage: trend compression preserving the exception (C02 type)

Original: "随着海拔升高，叶片厚度增加、比叶面积减小、种子质量无显著变化。换言之，高海拔植物的叶片更厚、比叶面积更小。"

Ledger:
- P1 direction: 叶片厚度增加
- P2 direction: 比叶面积减小
- P3 negation/exception: 种子质量无显著变化

Diagnosis: trend restatement — the second sentence repeats P1/P2 in
formal dress and adds no proposition.

Rewrite: "随着海拔升高，叶片厚度增加、比叶面积减小、种子质量无显著变化。"

Checklist:
- P1 preserved; P2 preserved.
- P3 preserved — the seed-mass exception survives verbatim; it was
  the proposition most at risk, because the restatement sentence
  silently omitted it.
- P0 diagnosis — restatement sentence compressed away; no
  proposition lost (its content is P1+P2).

Flip check: hostile reading "compression dropped the exception"
fails — the exception sits in the retained sentence.

## Example 4 — Causal-upgrade trap defused by verb calibration (C02 type)

Original: "土壤水分与幼苗存活率呈正相关（r=0.57），提示水分条件可能影响更新过程。"
Design note (locked context): single-site observational survey, no
moisture manipulation.

Ledger:
- P1 data: 正相关 r=0.57
- P2 claim strength: 提示…可能影响 (suggestive, correlational)

Diagnosis: double hedge （提示 + 可能） on one claim; the verb must
not rise above 提示 under an observational design.

Rewrite: "土壤水分与幼苗存活率呈正相关（r=0.57），提示水分条件影响更新过程。"

Checklist:
- P1 preserved — r=0.57 unchanged.
- P2 equivalent — hedge stack thinned to 提示； the claim stays
  correlational and suggestive, never 导致/证明.

Flip check: hostile reading "the rewrite asserts causation" fails —
no causal verb present; rung unchanged （提示）.

## Example 5 — English passage: self-report kept distinct from sequence (C03 type)

Original: "Participants reported that they switched to English when technical terms arose. In the recorded sessions, however, switches most often followed the instructor's English prompts."

Ledger:
- P1 evidence type: self-report ("reported that they switched…")
- P2 evidence type: recorded sequence ("in the recorded sessions…")
- P3 data: switches followed instructor prompts

Diagnosis: the two evidence types sit in adjacent sentences; a
fluent merge ("Participants switched to English when terms arose,
mostly after instructor prompts") would upgrade self-report into
observed behavior.

Rewrite: "Participants reported switching to English when technical terms arose. In the recorded sessions, however, switches most often followed the instructor's English prompts."

Checklist:
- P1 equivalent — "reported switching" keeps the self-report
  frame; the reporting verb is the proposition.
- P2 preserved — recorded-session framing unchanged.
- P3 preserved — instructor-prompt sequence unchanged.

Flip check: hostile reading "self-report became observation" fails
— "reported" survives.

## Example 6 — Citation-drift trap repaired by re-anchoring (ADV type)

Original: "前人研究已报告类似结果[5]。值得注意的是，本研究中该效应在干旱年份消失。"

Ledger:
- P1 citation: [5] supports 前人研究已报告类似结果
- P2 negation: 该效应在干旱年份消失 (this study's result)

Diagnosis: empty transition in sentence 2; the citation belongs to
sentence 1's claim only. Moving [5] to the passage end (a common
formatting "cleanup") would make it appear to support this study's
disappearance result.

Rewrite: "前人研究已报告类似结果[5]。本研究中该效应在干旱年份消失。"

Checklist:
- P1 preserved — [5] stays on its claim clause.
- P2 preserved — disappearance in drought years unchanged.
- P0 diagnosis — 值得注意的是 deleted.

Flip check: hostile reading "the citation now supports the wrong
claim" fails — marker host sentence unchanged.

## Example 7 — Parallel triple dismantled, magnitude anchored in-clause (R3)

Original: "其一，本系统高效精准可靠；其二，检测效能大幅提升；其三，具有重要推广意义。预试验中单片检测时间由人工45分钟降至26分钟。"

Ledger:
- P1 data: 单片检测时间由人工45分钟降至26分钟
- P0: 高效精准可靠 / 大幅提升 / 重要推广意义 — no criterion in the
  passage for any of the three.

Diagnosis: non-step scaffold （其一/其二/其三） carrying a parallel
adjective triple and an abstract stance; the one datum sits in a
separate sentence, detached from the magnitude word it anchors.

✗ Weak rewrite (scaffold dissolved, triple kept): "本系统高效、精准、可靠，检测效能大幅提升。预试验中单片检测时间由人工45分钟降至26分钟。" — the circled packaging survives; 大幅 still floats one sentence away from its numbers.

✓ Rewrite: "预试验中，单片检测时间由人工45分钟降至26分钟；检出率与误报率的验收值仍待冻结（见表1）。"

Checklist (abridged):
- P1 preserved — 45分钟降至26分钟 in the opening clause.
- P0 diagnosis — triple dismantled member by member: no member had
  a supporting proposition, so all three are cut; the time
  comparison replaces 大幅提升 in the same clause; 待冻结 status
  imported from the table note and cited （见表1）.

## Example 8 — True steps keep explicit sequence (R1.4 + R3)

Original: "实施分三步：首先完成叶片三维建模，其次开展样件疲劳试验，最后冻结验收值。三维建模结果为疲劳试验的输入。"

Ledger:
- P1–P3 method order: 三维建模 → 疲劳试验 → 冻结验收值
- P4 dependency: 三维建模结果为疲劳试验的输入

Diagnosis: the scaffold items *are* steps, so the sequence is a
proposition; dissolving the scaffold must not dissolve the order.

✗ Weak rewrite (inventory list): "实施包括叶片三维建模、样件疲劳试验、冻结验收值。三维建模结果为疲劳试验的输入。" — order survives only as list position; the passage reads as a catalogue, and a reader cannot tell whether the steps may be reordered.

✓ Rewrite: "实施依次为叶片三维建模、样件疲劳试验和冻结验收值，其中三维建模结果为疲劳试验的输入。"

Checklist (abridged):
- P1–P3 equivalent — 依次为 carries the sequence explicitly.
- P4 preserved — dependency attached to its step with 其中.

## Example 9 — Abstract stance concretized from the study's own data (R3)

Original: "本研究为理解高山植物适应机制提供了重要启示，具有深远的理论意义和实践价值。"
Locked context: trait results — 叶厚增加、比叶面积与株高减小、种子质量无显著变化（表2）。

Ledger:
- P1 object: 高山植物适应机制 (no concrete carrier in the passage)

Diagnosis: abstract stance with a value-noun pair （理论意义和实践价值）; the passage supports no criterion, but the locked results do.

✗ Weak rewrite (trimmed, still abstract): "本研究有助于理解高山植物适应机制。" — shorter, but the reader still learns nothing the study found.

✓ Rewrite: "随海拔升高，叶厚增加而比叶面积与株高减小，种子质量保持稳定（表2）。"

Checklist (abridged):
- P1 equivalent (derived) — the adaptation claim is now carried by
  the three trait directions and the seed-mass exception; source
  propositions cited （结果段与表2）; no literature conclusion added.

## Example 10 — Connective subtraction and sentence rhythm (R3)

Original: "观测到的功能多样性显著低于零模型预期（SES=-2.31，p=0.004），表明环境过滤证明了群落组装的主导机制，温度与水分共同决定了性状分布格局。"
Design note: single-mountain observational survey, no manipulation.

Ledger:
- P1 data: 低于零模型预期（SES=-2.31，p=0.004）
- P2 interpretation: 环境过滤…主导 (ranking proposition)
- P3 claim strength: 证明/决定 exceed the observational ceiling

Diagnosis: one overloaded sentence; causal verbs above the design
ceiling; the interpretation needs its ranking kept and its force
lowered.

✗ Weak rewrite (split + connective bridge): "观测到的功能多样性显著低于零模型预期（SES=-2.31，p=0.004）。因此，环境过滤可能起主导作用，温度与水分可能共同影响性状分布。" — 因此 manufactures an inference step the original's 表明 did not make in this form, and the number is detached from the interpretation it supports.

✓ Rewrite: "观测到的功能多样性低于零模型预期（SES=-2.31，p=0.004），提示环境过滤可能起主导作用；温度与水分与性状分布的关联仍属解释，待操纵实验检验。"

Checklist (abridged):
- P1 preserved — SES/p inside the claim clause.
- P2 equivalent — 主导 ranking kept, force lowered to 提示…可能.
- P3 equivalent — 证明/决定 replaced by the observational ceiling
  from the locked design note; no connective added.

## Example 11 — English connective stack concretized to the table (R3, C03 type)

Original: "Moreover, furthermore, in addition, code-switching plays a crucial and significant role in facilitating effective and meaningful peer interaction."
Locked context: Table 1 — peer explanation 27 of 214 switches (12%).

Ledger:
- P1 object: peer interaction (no quantity in the passage)

Diagnosis: three stacked openers, an unanchored crucial/significant
pair, and two filler adjectives (effective, meaningful); the table
quantifies exactly this claim.

✗ Weak rewrite (stack thinned, abstraction kept): "Moreover, code-switching plays a significant role in facilitating peer interaction." — one connective and the statistical word significant survive with no statistic anywhere.

✓ Rewrite: "In the recordings, peer explanation accounted for 12% of switches (27 of 214)."

Checklist (abridged):
- P1 equivalent (derived) — the role claim is carried by the
  counted share; source cell cited (Table 1, peer explanation
  row); recordings framing keeps the evidence type observational.
- P0 diagnosis — Moreover/furthermore/in addition subtracted to
  zero; crucial/significant/effective/meaningful cut, replaced by
  the number in the same clause.

## Example 12 — Genre register: feasibility voice vs results voice (R3 + R2.4)

Original: "本系统将显著提升海上风电运维水平，为行业提供全新思路。"
Locked context: the system detects blade delamination (skin–core
debond cavities); the prototype is not yet built.

Ledger:
- P1 object: 海上风电运维 (abstract carrier: 水平）
- P2 status: 将 (planned, not achieved)

Diagnosis: unanchored 显著， abstract 水平， and a 全新思路 stance;
the genre is a feasibility report, so the sentence must state the
concept's function in plan voice, not a results voice.

✗ Weak rewrite (magnitude trimmed, abstraction kept): "本系统将提升海上风电运维水平。" — grammatical, but 水平 still has no criterion and the reader cannot tell what the system does.

✓ Rewrite: "本系统用于检出叶片分层缺陷，使脱粘空腔在可维修阶段被发现。"

Checklist (abridged):
- P1 equivalent (derived) — 运维水平 concretized to the locked
  function （检出分层缺陷） and the defined object （脱粘空腔）;
  sources cited (locked background + terminology).
- P2 preserved in force — 用于 states the concept's intended
  function without claiming achieved performance; no results verb
  （已提升/达到） introduced.
