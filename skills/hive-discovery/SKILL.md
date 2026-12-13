---
name: hive-discovery
description: Discover which AI assistants, models and local inference engines a person can use, what they cost, how to control them and which tasks they suit. Use for first-time hive recruitment, a changed machine or plan, an unfamiliar harness, or a request to inventory or pilot models before delegating. Can run independently of hive-mind.
---

# Hive discovery

Answer a decision. Which available workers could help with this person's task, under their constraints, and how would the lead use them? An inventory request ends with findings. A planning request ends with a proposed team. Neither starts the project.

## Start with the person and the task

Use current instructions, explicitly selected preferences and existing evidence. Identify the work, required inputs and outputs, data boundaries, allowed spend, time and worker limits. Ask only about missing choices that would change the recommendation. If the user lists allowed tools, stay within that list. For an unfamiliar setup, begin with the current assistant and exposed worker tools. A single assistant may be sufficient.

Keep **preferences**, **observations** and **permission for this task** separate. Another user's roster supplies none of them. For a returning user, recheck only what matters to today's decision. A changed login can invalidate billing evidence without invalidating a past quality comparison.

When revisiting a setup, [hive-memory](../hive-memory/SKILL.md) can supply relevant preferences or past pilot evidence if available and allowed. Check changed conditions before relying on it. After a meaningful pilot, return a sanitized lesson for the lead to capture, or save it yourself if running independently with retention allowed. Keep account details and live access decisions out of memory.

## Discover only relevant options

Start with read-only evidence. Inspect exposed tools, configured integrations, known executable locations, version and help output, and documented status or model listings that are safe to query. Use official sources for changing product claims when needed. Distinguish public plan terms from actual account entitlement. Avoid broad filesystem searches, credential files, raw environment dumps and identifying account details.

Treat each combination of **interface, account alias, provider and model** separately. The same model in a desktop app and a CLI can draw on different plans. A local client can call a remote service. A missing login inside a restricted environment leaves the host login unknown.

For each plausible option, resolve the facts that could change assignment.

- **Access and cost.** Separate installed, listed, signed in, included in plan, and successfully exercised. Check quota, overages, routing and fallback where relevant. State the source and date of any prices or usage estimates. Mark unknowns explicitly. A working response proves neither cost nor future availability.
- **Control.** Find the exact supported way to select the model, restrict tools and writes, supply input, collect output, observe completion and stop the worker. Note whether it supports independent dispatch or only human use. Give a reproducible command with placeholders or a short UI route when verified. Avoid invented flags.
- **Fit.** Check the capabilities the work actually requires, such as image input, file edits, long context, structured output or parallel sessions. For local inference, distinguish model limits from the running engine's configured context, available memory, concurrency and usable prompt budget after reserving space for tools and replies.

Inventory alone grants no authority to install, authenticate, start services, change settings, transmit project material or incur charges. If billing or fallback is unclear, keep that option out of live use until it fits the user's authorization. Never silently substitute an excluded route. Continue with known options.

## Pilot only when useful and authorized

Skip live calls for inventory-only requests. When a pilot could change a choice and is within scope, test the smallest representative task on synthetic or approved inputs. Respect the available budget and include ongoing resource use. For a comparison, hold the task and judging criteria constant. Examples include finding a planted contradiction in numbered requirements, predicting the consequence of a button from a screenshot, or repairing a failing test in a disposable project.

Record the resolved model if observable, returned artifact, result against the expected answer, significant errors, elapsed time and any measured quota or memory change. Treat startup, successful delivery and correct output as separate observations. A short prompt does not demonstrate long-context reliability. A timeout leaves completion uncertain. Check for ongoing work before retrying. Stop only resources you started for the pilot and remove your temporary data when done.

## Return a usable roster

Scale the answer to the question. Here is one example of an inventory result.

| Option and evidence | Cost and constraints | Control and observed result | Recommended role or gap |
| --- | --- | --- | --- |
| Local engine, one running slot, configuration inspected | Local only, 8K context | Manual UI, no dispatch exposed, no pilot requested | Short checks by hand. Keep ownership with the lead. |

Name the smallest viable team, alternatives, blocked routes and the next fact that would change the choice. Distinguish tested strengths from hypotheses. If nothing else qualifies, explain what the current lead can do alone. Hand the roster to **hive-mind** when coordination is requested. Use **coordinator-setup** for configuring the delegate runtime, or **model-benchmark** for its controlled engineering benchmark, only when relevant and available.

Reuse the existing task record. Save a separate profile only on request, under the user's chosen scope, with sanitized evidence, observation date and recheck triggers such as changed plans, model versions or hardware. Retire obsolete entries when refreshing it. A saved recommendation never grants permission to launch.
