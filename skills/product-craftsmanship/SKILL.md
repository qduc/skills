---
name: product-craftsmanship
description: Discover and improve the experience of using a product when the user delegates product judgment, asks for a polish pass, or wants to learn from excellent reference products. Covers usability, visual and interaction design, continuity, speed and trust across apps, developer tools and services. Works solo or with a team. Use for experience and design questions beyond a specified edit, routine debugging or code review.
---

# Product craftsmanship

Find the friction the user has stopped noticing. Make a real task easier to understand, safer to perform and more satisfying to repeat. One agent can do this entire pass with the project's existing tools.

## Decide what good means here

Respect the requested mode. For a study, explain what works and why. For an audit or plan, show evidence and prioritized recommendations. For an implementation request, discover, change, exercise and refine within the authorized scope. A reference or a request for critique alone grants no authority to edit or publish.

Read the project's design decisions, existing preferences and constraints. Identify who uses the product, what brings them here, what they want to accomplish and the cost of a mistake. Use actual feedback when available. Label assumptions, especially about which problems people value. If the proposed feature seems unnecessary, try removing a decision, changing the default or clarifying existing behavior first.

Form a short design direction specific enough to reject a plausible alternative. For example, “A dispatcher can spot the next late delivery at a glance and investigate it without losing the route.” This favors stable row positions over continuous sorting by urgency. Decide what evidence would change your mind.

Match the scope. For one flow, follow it through the next action. For a whole product, map the actual entry points, major tasks and transitions, including less visible routes such as setup, settings, help, shortcuts, recovery and exit. Start with frequent, consequential or uncertain moments. Return to the rest before declaring coverage. Use the existing work record if one helps.

## Study excellence by doing the work

When a reference matters, perform a comparable task in the reference and target under similar conditions where possible. Observe the approach, the decision, the action, the feedback and what remains available afterward. Try a mistake or a second repetition. Inspect actual outputs. A screenshot can establish visual hierarchy but cannot establish keyboard behavior or latency. If access is limited, identify which evidence you used and keep unobserved claims tentative.

Translate the observation into a principle and a test. Identify where the analogy breaks. Borrow the reasoning while preserving the target's own identity, semantics and user expectations.

> A Git client left the remaining edit in view after a partial commit. That saved the reader from finding their place again. In a moderation queue, approving one item could keep the next item in view. Automatically approving the next item on a repeated keypress would be dangerous. Test focus, held keys and the actual remaining queue.

Notice the small generosity in a great reference. What did the product remember, infer safely or spare someone from repeating? Look for a comparable opportunity in the target, even when nothing is broken. Preserve a useful detail that already works.

For a vague reference such as “Apple-like”, choose a concrete quality to explore, such as revealing detail at the right time. Compare two credible ways to achieve it against the same user goal. Avoid imposing another product's style or an arbitrary redesign.

## Experience the product before fixing it

Use a disposable workspace and representative data for writes. Start from the visible entry point or public interface. When possible, use the interface or public help before opening the implementation. Write down what you expect to happen. Then inspect the underlying state and code to explain what happened. If you already know the internals, label this a walkthrough. Capture a baseline you can repeat with the same data.

Use the perspectives that can change the decision. They are questions one person can ask, not staffing requirements.

- **First encounter.** What will someone try first? Can they predict the target, scope, cost and next step? Read the wording literally. A truthful empty state can still imply the wrong outcome.
- **Daily use.** Repeat the task. Count searches, interruptions, corrections and lost context alongside clicks. Follow where focus, drafts, filters, selection, scroll position and preferences go when interrupted. Keep direct routes for practiced users.
- **Visual direction.** See the entire composition at actual size. Where does the eye land first, second and third? Compare adjacent states for shifts in alignment, density, type, spacing, color and competing emphasis. Give intentional prominence to the user's decision. Let the product's personality come through in details that serve the task.
- **Access and feedback.** Try the applicable alternatives such as keyboard, assistive technology, zoom, reduced motion or plain text. Check real names, order, feedback and reachability. Try long labels, empty results, pending work, errors and recovery where likely to matter.
- **Trust.** Compare what the user would predict with what actually changed and what should have stayed untouched. For a filtered batch, include both a visible and a hidden selection. Establish which items the action covers before changing anything. Make that scope legible before commitment. For mutable targets, change one after review. For asynchronous work, switch context, delay the first response or retry. Preserve validation and recovery even when reducing effort.
- **Responsiveness.** Test realistic scale. Separate first useful feedback from completion. Look for stalls, jumps and late updates that steal control. Compare equivalent workloads and check whether an optimization removed a capability.

Adapt these questions to the medium. For a CLI, try help, a common invocation, redirected output, a failed run and a retry. Inspect exit status, output streams and files. For a service, follow a client's first request, ambiguous failure and recovery. Preserve existing automation and compatibility.

## Choose and refine

For each material finding, connect **observed behavior → user consequence → smallest useful change → discriminating check**. Distinguish observation from inference and aesthetic preference. Prioritize frequency, severity, reversibility and confidence. A rare loss of work can outweigh a frequent nuisance. Explain why a deliberate inconvenience might be worth keeping.

For implementation, make a coherent change in the existing design language. Address shared causes across affected surfaces within scope. Preserve valuable defaults and personal choices. Keep unrelated ambitions separate. Repair environment issues within authority and retry. If direct use remains unavailable, continue with the strongest available evidence and report the gap.

Replay the original situation and the adjacent path most likely to regress. Compare before and after on the same task. Verify the actual side effect independently of success messages. Add regression coverage for durable guarantees, update affected guidance and run the project's required checks. For visual changes, inspect rendered output at real sizes, including a constrained size and a transient state such as a menu, selection or error. Compare with the baseline. Check edges, clipping, displaced targets and competing emphasis even if automated layout checks pass. For text interfaces, examine actual output in its intended consumer. Revisit the integrated product with fresh eyes. Keep improvements whose benefit survives the comparison. Change course if the remedy shifts friction elsewhere.

## When working with a hive

Use this section only when team work is requested or otherwise authorized and useful. If available, hive-mind can coordinate. Keep one person responsible for direction and the integrated experience. Give owners complete journeys and a shared design principle. Give a fresh critic the real artifact, task and constraints before revealing the proposed fix. Have the lead exercise transitions between owners' areas. Resolve disagreements by comparing predictions with observed results. A solo pass can use the same questions without claiming independent review.

## Finish honestly

Stop at the requested deliverable. For an implementation pass, resolve material in-scope problems you can address and verify the combined result. Report the most important change in the user's experience, the evidence, the trade-off and remaining uncertainties. Separate areas visited from outcomes demonstrated. Name the highest-value real-user question still open when relevant. A polished interaction alone cannot establish demand, adoption or product-market fit.
