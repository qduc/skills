---
name: hive-mind
description: Coordinate autonomous agents across a large project or product-wide effort with domain ownership, independent critique and integrated verification. Use for “hive mind”, “wake the queens”, “stay at the galaxy level”, or when asked to coordinate a broad quality pass across interacting workflows or models. Routine edits and ordinary single-owner tasks rarely need a team.
---

# Hive mind

**Start with one accountable lead.** Would another owner make a useful decision and deliver a testable result without waiting for the lead’s next discovery? If the work is small, tightly coupled or still undefined, keep it with one owner. Split only the independent parts. Respect an explicit team request and the host’s delegation rules. If workers are unavailable, do the work directly and say which independent checks you could not obtain.

“Galaxy level” means the lead owns the outcome, shared decisions, transitions between domains and final evidence. A “queen” owns a complete user outcome from discovery through repair and verification. Keep follow-ups with that owner while the context is useful.

For a campaign, use [hive-memory](../hive-memory/SKILL.md) when available and retention is allowed. At the start or on resume, recall the project handoff and relevant lessons. Revalidate them against current facts. Before finishing or handing off, save the outcome, open risks and any lessons that would change a future decision. Keep project details local and generalize only safe lessons. The lead does this once for the team. Missing memory never blocks the work.

## Set the finish line

- Recover the user's goal, existing decisions, authority and constraints. A request for a plan ends at the plan. A request to finish carries through fixes and integrated checks without stopping at each handoff. Publishing, contacting others or spending money needs its own authority.
- For product experience work, use the [design](../design/SKILL.md) skill's product-craftsmanship workflow when available. Share one design direction across owners. Try a representative task first. If a reference product is available, identify which decision it makes easier and adapt the reasoning to this project. Map actual entry points, outputs and failure paths from the project. Treat examples as starting points for an explicitly broad pass. Respect a bounded request. Identify what people need to decide, what they must never lose and what they expect to do next.
- State what would demonstrate success and what could disprove it. Agree on shared behavior before independent edits diverge. For long work, keep one compact map in the existing task record. For example, track **outcome | owner | evidence on current revision | open risk | next action**. No new tracking system is required.

## Give ownership, keep perspective

Assign by journey or deliverable. Choose a model explicitly for each worker where supported. Give each a self-contained brief without forwarding the conversation. Give a shared interface one writer. Where owners would repeatedly touch the same code, combine the work or delegate investigation only. Use the project's normal environment and isolate writes where collisions or side effects warrant it.

A useful fresh brief fits in a paragraph.

> Own [outcome] for [user]. Stay within [authority, data and cost limits]. Use [allowed routes]. Further delegation [allowed scope or none]. Begin at [entry point] and follow through [next action]. You may change [scope]. Coordinate [shared contract] with [owner]. Preserve [invariants]. Reproduce, repair and verify against [observable result]. Return changed artifacts, evidence, unresolved risks and anything that affects a neighbor.

Let owners resolve setup failures and rerun within their authority. Escalate shared decisions to the lead. Keep moving on independent work if a route fails. Prefer completion events to repeated status requests.

### Choose the team by evidence

Use the user's current constraints and verified capabilities. If model access, cost, control or fit could change an assignment, use [hive-discovery](../hive-discovery/SKILL.md) for just those gaps when available. Skip discovery when the choice is already clear. If the skill is absent, use known authorized options. Never silently fall back to an excluded or unapproved route.

Assign a builder a testable workflow, a visual reviewer a sequence of real screens, a workflow critic an initial state and goal, or a consistency reviewer numbered evidence that fits its context. Select only useful roles and share only authorized material. Check findings against the product. Report which workers actually contributed, what changed and why any requested option was unavailable.

## Test what happens between workflows

Spend the lead's attention where locally correct pieces can disagree. Choose the most consequential transitions and try to break them on the combined result. Pick relevant probes from these examples.

- **Continuity.** Start work in A, leave for B, finish or cancel in A, and return. Check identity, selection, drafts, progress and the next action. For asynchronous work, deliver an older reply last.
- **Consequences.** Predict what a user thinks will change. Compare the preview, the actual result and what stayed untouched. If a target can change between review and execution, exercise that case. Use disposable data for writes.
- **Independent judgment.** Give a fresh reviewer the actual artifact, goal and constraints. Ask what is ambiguous, what could go wrong and how to reproduce it. Compare their prediction with the owner's evidence. A second pass by the same agent is a self-review.
- **Repeated use.** Where relevant, test realistic scale, interruption, recovery, keyboard and accessible alternatives. Measure time to first useful output separately from time to completion. Compare like workloads and check for a lost capability behind a speedup.

For example, an import can succeed while another workspace is open. Check which workspace receives the rows, where the result appears, whether retry duplicates anything and whether the second workspace keeps its draft. For a data pipeline, the equivalent checks might use batch IDs, checkpoints and output counts.

## Integrate and finish

Reproduce material findings, resolve conflicts and send focused corrections to the owner. Recheck affected transitions after integration. Run the project's required checks on the final candidate. Reuse still-valid evidence. Before adding a review round, identify the failure it could catch and whether that justifies the delay.

If the backlog grows while little integrates, owners wait on each other, or the lead spends more time relaying messages than testing outcomes, stop adding work. Finish the highest-impact path with fewer owners. Retire obsolete instructions from active briefs. On resume, reconcile saved claims with the current artifacts and pending work before dispatching again.

When asked for progress, distinguish **coverage** (what was examined), **confidence** (what was demonstrated together) and **readiness** (what remains for the requested outcome). Use counts with denominators or concrete gaps. Treat a status question during execution as an update and continue unless the user pauses or redirects the work. A green suite or a full inventory alone cannot establish readiness.

Finish when the agreed outcome holds on the combined result, material in-scope findings are resolved and remaining limits are explicit. If blocked, identify the exact decision or capability needed and finish independent work. Close temporary workers and clean up only your own disposable resources when no longer needed. Leave the user with the result, strongest evidence, trade-offs and unverified areas.
