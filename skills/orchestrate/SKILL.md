---
name: orchestrate
description: >-
  Plan, dispatch and evaluate a multi-part request through pier: a written plan with
  checkable acceptance criteria, waves of parallel Pi runs, and an independent
  evaluator run before reporting done. Use before the first pier run of a request
  with several deliverables or new code beyond a small edit.
---

# orchestrate

The main session plans, decides and judges; Pi runs do the legwork. This skill is the
loop; the pier skill has the commands. An unplanned split serializes the work, and a
criterion nobody checks ships broken.

## 1. Plan

Before the first dispatch, write the plan in the reply:

- **Outcome and acceptance criteria.** Each criterion names what to run or open, what
  to observe, and what passes. "The panel scrolls independently" is a wish; "with the
  panel full at 1280×800, the page does not scroll and the panel's last control is
  reachable by scrolling the panel" is a criterion.
- **Cross-cutting criteria** (whole-page layout, an end-to-end flow, startup) get their
  own lines: no single worker owns them, so only the evaluator checks them.
- **Domain checklist**: if an acceptance checklist exists for the domain (a skill or a
  file), note its path. The evaluator checks it on top of the plan's criteria, which
  catches what the plan left out.
- **Deliverables**, split by module or concern, not by stage. Shared interfaces (types,
  schemas, fixtures) are written to files here first; each deliverable lists the files
  it writes, the files it reads, and what it waits for.
- **Size**: one deliverable = one pier run that finishes within the run deadline.
  Bigger work (a whole app, a stack of features) is split further: a deadline hit costs
  a `send "continue"` round.
- **Skeleton first**: a new app, service or UI starts from the official scaffold or
  template (the framework's init command, an official layout block), and the skeleton
  passes evaluation before workers fill it in. Workers extend a checked skeleton; they
  do not invent one.

Tiny edits, tightly coupled changes and decisions stay here.

## 2. Execute

- Independent deliverables start in **one tool-call block**, one background `pier run`
  each, before waiting for any result; one agent can have several concurrent runs.
  Deliverables beyond the free slots (pier skill) go in the next wave.
- Writers in the same wave own disjoint files.
- A brief is self-contained: goal, paths to read, files it owns, constraints, and a
  `Verify` list holding every acceptance criterion of the deliverable, including those
  that need the running product. A requirement stated only in prose goes unchecked.
- While a wave runs, write the next wave's briefs or the evaluator brief. Dependent
  work starts when its inputs land, with their findings in its brief.

## 3. Evaluate

- After each integration point (the skeleton, a merged wave, a finished feature), run
  `evaluator` on the integrated result. Its brief: the outcome, every acceptance
  criterion (deliverables plus cross-cutting), the domain checklist path, how to start
  and stop the product, and where to save screenshots. Leave out the workers' reports:
  the evaluator judges the artifact, not the claims. It can overlap the next wave only
  if that wave does not change what it checks.
- A failed criterion goes back to the worker session that owns it:
  `pier send <ref> "<criterion> failed: <evidence>"`, then that criterion is checked
  again. After two failed rounds, decide here: rewrite the spec, split it, or take it
  over.
- Spot-check one cited verdict. Judge here what a script cannot: for UI, read two or
  three of the evaluator's screenshots.
- Report done only with an evaluator pass, or name the criteria still failing.
