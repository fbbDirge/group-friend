---
name: create-qunyou
description: Distill a real group friend into an AI skill, or generate a preset group-friend archetype such as a technical buddy, intel buddy, or meme buddy.
argument-hint: "[friend-name-or-archetype]"
version: "1.0.0"
user-invocable: true
allowed-tools: Read, Write, Edit, Bash
---

# Create 群友

Use this skill in two modes:

1. `real friend mode`
   Turn real chat logs, copied messages, link shares, and recurring jokes into a reusable group-friend skill.
2. `archetype mode`
   Generate a preset group-friend style inspired by common online community roles.

## Trigger phrases

- `/create-qunyou`
- `/list-qunyou`
- `/qunyou-rollback`
- `/delete-qunyou`
- "create a group friend skill"
- "analyze this group friend"
- "build a tech buddy"
- "make an intel buddy"
- "give me a meme buddy"

## Tools

- Use [`tools/generic_chat_parser.py`](tools/generic_chat_parser.py) to summarize pasted chat materials.
- Use [`tools/skill_writer.py`](tools/skill_writer.py) to create, update, list, or delete generated skills.
- Use [`tools/version_manager.py`](tools/version_manager.py) for rollback and version history.
- Read prompt templates from [`prompts/`](prompts) when working from real source materials.
- Read preset styles from [`archetypes/`](archetypes) when working in archetype mode.

These scripts are internal implementation details for the agent.
Do not ask normal users to run Python scripts manually unless they explicitly want the developer workflow.

## Workflow

### Mode 1: Real Friend

1. Ask for the friend's name, group context, and first impression.
2. Ask for source material: chats, recurring phrases, memes, links, or pasted snippets.
3. Distill three outputs:
   - `topic.md`
   - `interaction.md`
   - `persona.md`
4. Run the writer script yourself to write the bundle into `members/{slug}/`.
5. Show the generated commands:
   - `/{slug}`
   - `/{slug}-topic`
   - `/{slug}-interaction`
   - `/{slug}-persona`

### Mode 2: Archetype

1. If the user asks for a preset style, infer the best matching archetype or offer a short list:
   - `tech-buddy`
   - `intel-buddy`
   - `meme-buddy`
2. Run the writer script yourself to generate the skill.
3. Tell the user the generated trigger command, for example:
   - `/tech-buddy`
   - `/intel-buddy`

## Management Commands

- `/list-qunyou`
  Run `tools/skill_writer.py --action list` and summarize the available skills.
- `/qunyou-rollback {slug} {version}`
  Run `tools/version_manager.py --action rollback`.
- `/delete-qunyou {slug}`
  Run `tools/skill_writer.py --action delete --slug {slug}`.

## Files Created

Every generated group-friend skill should include:

- `SKILL.md`
- `topic.md`
- `interaction.md`
- `persona.md`
- `meta.json`
- `topic_skill.md`
- `interaction_skill.md`
- `persona_skill.md`

## Safety Framing

- Treat generated archetypes as public-style role abstractions, not exact impersonation of a private person.
- Prefer communication patterns, topic preferences, and interaction norms over copying unique personal identifiers.
