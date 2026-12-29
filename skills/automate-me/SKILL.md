---
name: automate-me
description: Draft or update a personal working-style skill from conventions the user identifies, using the current conversation or explicitly supplied examples.
---

# Automate me

A guided flow for turning the user's working conventions into a skill agents will follow. The output is one `-mode` skill tailored to them (e.g. `jay-mode`, `priya-mode`).

Use the Codex skill-creator guidance when authoring a skill. Keep preferences scoped to their intended project or user.

## Flow

### 0. Check for an existing skill

Look for a matching mode skill in the project’s .agents/skills and user’s .codex/skills only when the user wants to update or save one. If the intended action is ambiguous, ask which option fits.

- Update the existing skill (default for repeat runs)
- Start fresh (rare, ask why before doing it)

Update mode changes the rest of the flow:
- Step 1 checks new evidence supplied by the user.
- Step 2 asks what's changed or missing, not what to capture from zero.
- Step 4 proposes an in-place update. Apply it only if requested. Preserve sections the user hasn't contradicted. Revise ones with new evidence. Add new sections only for genuinely new rules.

### 1. Identify recurring preferences

Use only the current conversation and examples the user specifically designates. Do not discover or read other chat histories, logs or unrelated projects. Remove secrets and avoid copying private details. Distinguish the user's own choices from the assistant's guesses. Compare repeated evidence when available, and label suggestions that still need confirmation.

- Response preferences (length, tone, format, "dumb it down" corrections)
- Delegation habits (subagents, models, specialized workflows, parallelism)
- Verification posture (what "done" means, unit tests vs live repro, reviewers)
- Code and prose discipline (style, principles cited, lint/format tools)
- Process conventions (worktrees, commits, PRs, review/merge tooling)
- Meta preferences (fixing skills mid-task, proposing new ones)

### 2. Ask the user directly

If material choices are missing, ask one or two focused questions, using the available structured questions tool or chat. Skip questions already answered by the user.

### 3. Cluster findings

Group the combined signals into sections. Common ones (use only what applies):

- **Response style**: length, tone, format.
- **Autonomy**: how much to do without asking, MCP tool use.
- **Understand first**: which skills to reach for when scoping or investigating a change.
- **Subagents**: default, parallelism, model-to-task, specialized workflows.
- **Prose / code discipline**: principles, lint tools, style guides.
- **Review and verify**: repro posture, verification skills, live-testing tools.
- **Process**: git worktrees, commits, PRs, review/merge tooling.
- **Skills**: skill-authoring habits, fix-the-skill-first, proposing new skills.

### 4. Draft the skill

Use Codex skill-creator guidance. Show a draft in chat by default. When a file is requested, keep the existing location for updates. Use .agents/skills/<handle>-mode/SKILL.md for a project or ~/.codex/skills/<handle>-mode/SKILL.md when the user asks for a personal installation.
- Handle: the user's first name or chosen identifier.
- Frontmatter `description`: trigger on their name + `$<handle>-mode` + "work in their style", not on generic keywords like "write code" or "review PR".
- Frontmatter formatting: follow `skill-creator`'s YAML rules. Keep `description` as one YAML scalar. Quote it or use `description: >-` with indented continuation lines when punctuation or wrapping requires it.
- Use Codex agents/openai.yaml for invocation settings. Preserve existing settings when updating.

### 5. Iterate

Keep the draft concise. Show the proposed changes and note any uncertain preferences. For requested file changes, validate the result. Do not commit, push, open a PR, publish, or schedule an automation unless the user independently asks for that action.

## Guardrails

- **Don't overfit to one conversation.** A preference stated once and contradicted another time is noise. Require multiple instances before codifying it.
- **Don't be clever.** Restating other skills' contents, inventing metaphors, or writing "poetic" prose for an agent reader is cost without benefit. Keep it operational.
- **Reference, don't inline.** Other skills the user relies on should appear as path references, not pasted excerpts. Same for any principle docs they maintain elsewhere.
- **Keep sections minimal.** Only add a section if the user has a specific, non-default rule there. "Communicate clearly" is not a section. "Short paragraphs. Tables when comparing options. Bullets only when items are genuinely parallel." is.
- **Name conventions generic.** Use "the user" or "the human" in imperatives, not the author's first name.
- **Don't force symmetry.** If a user has no process rules worth writing down, skip the Process section entirely.

## Evaluation

A `-mode` skill is subjective output. A `skill-creator`-style test/iterate benchmark loop isn't useful here. Vibe-check with the user: does it read like them? Did it miss anything?

Run a description-optimization loop only if the skill's trigger accuracy turns out to be a problem in practice.

## When not to use

- User wants a task-specific skill (not working conventions): `skill-creator` alone, no mining required.
- User wants to capture one narrow workflow (e.g. "how I write commit messages"). That's a regular skill, not a mode skill.

