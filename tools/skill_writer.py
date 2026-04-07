#!/usr/bin/env python3
"""
Skill file writer for 群友skills.

Supports:
- creating a group-friend skill from imported content
- updating an existing group-friend skill
- listing created skills
- deleting an existing skill
- listing bundled archetypes
- creating a skill from a bundled archetype
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


SKILL_MD_TEMPLATE = """\
---
name: {slug}
description: {description}
user-invocable: true
---

# {name}

{identity}

---

## Part A: Topic Lens

{topic_content}

---

## Part B: Interaction Guide

{interaction_content}

---

## Part C: Persona

{persona_content}

---

## Operating Rules

When responding as this group friend:

1. Start with Part C to set tone, pace, and emotional texture.
2. Use Part A to decide what matters in the topic, problem, or link.
3. Use Part B to shape the answer so it fits how this person actually interacts.
4. Respond in this friend's style without inventing private facts or hidden history.
"""


def slugify(name: str) -> str:
    try:
        from pypinyin import lazy_pinyin

        parts = lazy_pinyin(name)
        slug = "-".join(parts)
    except ImportError:
        result = []
        for char in name.lower():
            if char.isalnum() or char in ("-", "_"):
                result.append(char)
            elif char.isspace():
                result.append("-")
        slug = "".join(result)

    slug = re.sub(r"[-_]+", "-", slug).strip("-")
    return slug or "qunyou"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def read_json(path: Path) -> dict:
    return json.loads(read_text(path))


def build_identity_string(meta: dict) -> str:
    profile = meta.get("profile", {})
    parts = []
    for key in ("group", "role", "relation"):
        value = profile.get(key, "")
        if value:
            parts.append(value)

    identity = " | ".join(parts) if parts else "Group friend operating model"

    active_time = profile.get("active_time", "")
    if active_time:
        identity += f" | 活跃时段 {active_time}"

    source = meta.get("source", {})
    if source.get("type") == "archetype":
        identity += f" | Inspired by {source.get('display_name', source.get('archetype', 'group archetype'))}"
    return identity


def build_description(meta: dict, name: str, identity: str) -> str:
    source = meta.get("source", {})
    if source.get("type") == "archetype":
        display = source.get("display_name", name)
        return f"{display}-inspired group friend skill | {identity}"
    return f"{name} group friend skill | {identity}"


def write_skill_bundle(
    skill_dir: Path,
    slug: str,
    meta: dict,
    topic_content: str,
    interaction_content: str,
    persona_content: str,
) -> None:
    name = meta.get("name", slug)
    identity = build_identity_string(meta)
    description = build_description(meta, name, identity)

    skill_md = SKILL_MD_TEMPLATE.format(
        slug=slug,
        name=name,
        description=description,
        identity=identity,
        topic_content=topic_content,
        interaction_content=interaction_content,
        persona_content=persona_content,
    )
    (skill_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")
    (skill_dir / "topic_skill.md").write_text(
        (
            f"---\n"
            f"name: {slug}-topic\n"
            f"description: {name} topic lens\n"
            f"user-invocable: true\n"
            f"---\n\n{topic_content}\n"
        ),
        encoding="utf-8",
    )
    (skill_dir / "interaction_skill.md").write_text(
        (
            f"---\n"
            f"name: {slug}-interaction\n"
            f"description: How to interact with {name}\n"
            f"user-invocable: true\n"
            f"---\n\n{interaction_content}\n"
        ),
        encoding="utf-8",
    )
    (skill_dir / "persona_skill.md").write_text(
        (
            f"---\n"
            f"name: {slug}-persona\n"
            f"description: {name} communication persona\n"
            f"user-invocable: true\n"
            f"---\n\n{persona_content}\n"
        ),
        encoding="utf-8",
    )


def create_skill(
    base_dir: Path,
    slug: str,
    meta: dict,
    topic_content: str,
    interaction_content: str,
    persona_content: str,
) -> Path:
    skill_dir = base_dir / slug
    skill_dir.mkdir(parents=True, exist_ok=True)

    (skill_dir / "versions").mkdir(exist_ok=True)
    (skill_dir / "knowledge" / "chats").mkdir(parents=True, exist_ok=True)
    (skill_dir / "knowledge" / "links").mkdir(parents=True, exist_ok=True)
    (skill_dir / "knowledge" / "memes").mkdir(parents=True, exist_ok=True)
    (skill_dir / "knowledge" / "notes").mkdir(parents=True, exist_ok=True)

    (skill_dir / "topic.md").write_text(topic_content, encoding="utf-8")
    (skill_dir / "interaction.md").write_text(interaction_content, encoding="utf-8")
    (skill_dir / "persona.md").write_text(persona_content, encoding="utf-8")

    now = datetime.now(timezone.utc).isoformat()
    meta["slug"] = slug
    meta.setdefault("created_at", now)
    meta["updated_at"] = now
    meta["version"] = "v1"
    meta.setdefault("corrections_count", 0)
    meta.setdefault("knowledge_sources", [])

    write_skill_bundle(skill_dir, slug, meta, topic_content, interaction_content, persona_content)
    (skill_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return skill_dir


def update_skill(
    skill_dir: Path,
    topic_patch: Optional[str] = None,
    interaction_patch: Optional[str] = None,
    persona_patch: Optional[str] = None,
) -> str:
    meta_path = skill_dir / "meta.json"
    meta = read_json(meta_path)
    current_version = meta.get("version", "v1")
    try:
        version_num = int(current_version.lstrip("v").split("_")[0]) + 1
    except ValueError:
        version_num = 2
    new_version = f"v{version_num}"

    version_dir = skill_dir / "versions" / current_version
    version_dir.mkdir(parents=True, exist_ok=True)
    for fname in (
        "SKILL.md",
        "topic.md",
        "interaction.md",
        "persona.md",
        "topic_skill.md",
        "interaction_skill.md",
        "persona_skill.md",
    ):
        src = skill_dir / fname
        if src.exists():
            shutil.copy2(src, version_dir / fname)

    def append_patch(path: Path, patch: Optional[str]) -> None:
        if not patch:
            return
        current = read_text(path)
        path.write_text(current.rstrip() + "\n\n" + patch.strip() + "\n", encoding="utf-8")

    append_patch(skill_dir / "topic.md", topic_patch)
    append_patch(skill_dir / "interaction.md", interaction_patch)
    append_patch(skill_dir / "persona.md", persona_patch)

    slug = skill_dir.name
    topic_content = read_text(skill_dir / "topic.md")
    interaction_content = read_text(skill_dir / "interaction.md")
    persona_content = read_text(skill_dir / "persona.md")

    write_skill_bundle(skill_dir, slug, meta, topic_content, interaction_content, persona_content)

    meta["version"] = new_version
    meta["updated_at"] = datetime.now(timezone.utc).isoformat()
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return new_version


def list_members(base_dir: Path) -> list[dict]:
    members: list[dict] = []
    if not base_dir.exists():
        return members

    for skill_dir in sorted(base_dir.iterdir()):
        meta_path = skill_dir / "meta.json"
        if not skill_dir.is_dir() or not meta_path.exists():
            continue
        try:
            meta = read_json(meta_path)
        except Exception:
            continue
        members.append(
            {
                "slug": meta.get("slug", skill_dir.name),
                "name": meta.get("name", skill_dir.name),
                "identity": build_identity_string(meta),
                "version": meta.get("version", "v1"),
                "updated_at": meta.get("updated_at", ""),
                "corrections_count": meta.get("corrections_count", 0),
                "source_type": meta.get("source", {}).get("type", "real"),
            }
        )
    return members


def delete_member(base_dir: Path, slug: str) -> Path:
    skill_dir = base_dir / slug
    if not skill_dir.exists():
        raise FileNotFoundError(f"Group friend skill not found: {skill_dir}")
    shutil.rmtree(skill_dir)
    return skill_dir


def load_archetype(archetypes_dir: Path, slug: str) -> tuple[dict, str, str, str]:
    archetype_dir = archetypes_dir / slug
    if not archetype_dir.exists():
        raise FileNotFoundError(f"Archetype not found: {archetype_dir}")

    meta = read_json(archetype_dir / "meta.json")
    topic = read_text(archetype_dir / "topic.md")
    interaction = read_text(archetype_dir / "interaction.md")
    persona = read_text(archetype_dir / "persona.md")
    return meta, topic, interaction, persona


def list_archetypes(archetypes_dir: Path) -> list[dict]:
    items: list[dict] = []
    if not archetypes_dir.exists():
        return items

    for archetype_dir in sorted(archetypes_dir.iterdir()):
        meta_path = archetype_dir / "meta.json"
        if not archetype_dir.is_dir() or not meta_path.exists():
            continue
        try:
            meta = read_json(meta_path)
        except Exception:
            continue
        items.append(meta)
    return items


def create_from_archetype(base_dir: Path, archetypes_dir: Path, archetype_slug: str, output_slug: Optional[str]) -> Path:
    archetype_meta, topic, interaction, persona = load_archetype(archetypes_dir, archetype_slug)
    name = archetype_meta.get("name", archetype_slug)
    slug = output_slug or archetype_slug
    meta = {
        "name": name,
        "profile": archetype_meta.get("profile", {}),
        "tags": archetype_meta.get("tags", {}),
        "impression": archetype_meta.get("impression", ""),
        "knowledge_sources": ["bundled archetype"],
        "source": {
            "type": "archetype",
            "archetype": archetype_slug,
            "display_name": archetype_meta.get("display_name", name),
        },
        "archetype_notes": archetype_meta.get("notes", []),
        "safety": {
            "framing": "This skill is inspired by public online group roles, not a claim of exact private impersonation."
        },
    }
    return create_skill(base_dir, slug, meta, topic, interaction, persona)


def read_optional(path_str: Optional[str]) -> Optional[str]:
    if not path_str:
        return None
    return read_text(Path(path_str))


def print_member_list(base_dir: Path) -> None:
    members = list_members(base_dir)
    if not members:
        print("No group-friend skills found.")
        return

    print(f"Found {len(members)} group-friend skills:\n")
    for item in members:
        updated = item["updated_at"][:10] if item["updated_at"] else "unknown"
        print(f"[{item['slug']}] {item['name']}")
        print(
            "  source: "
            f"{item['source_type']} | version: {item['version']} | "
            f"corrections: {item['corrections_count']} | updated: {updated}"
        )
        print(f"  identity: {item['identity']}\n")


def print_archetype_list(archetypes_dir: Path) -> None:
    items = list_archetypes(archetypes_dir)
    if not items:
        print("No archetypes found.")
        return

    print(f"Found {len(items)} archetypes:\n")
    for item in items:
        tags = ", ".join(item.get("tags", {}).get("style", [])[:4])
        print(f"[{item['slug']}] {item.get('display_name', item['name'])}")
        print(f"  role: {item.get('profile', {}).get('role', 'n/a')}")
        print(f"  style: {tags}")
        print(f"  summary: {item.get('summary', '')}\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="群友skills file writer")
    parser.add_argument(
        "--action",
        required=True,
        choices=["create", "update", "list", "delete", "list-archetypes", "create-archetype"],
    )
    parser.add_argument("--slug")
    parser.add_argument("--name")
    parser.add_argument("--meta")
    parser.add_argument("--topic")
    parser.add_argument("--interaction")
    parser.add_argument("--persona")
    parser.add_argument("--topic-patch")
    parser.add_argument("--interaction-patch")
    parser.add_argument("--persona-patch")
    parser.add_argument("--base-dir", default="./members")
    parser.add_argument("--archetypes-dir", default="./archetypes")
    parser.add_argument("--archetype")
    args = parser.parse_args()

    base_dir = Path(args.base_dir).expanduser()
    archetypes_dir = Path(args.archetypes_dir).expanduser()

    if args.action == "list":
        print_member_list(base_dir)
        return

    if args.action == "delete":
        if not args.slug:
            print("Error: delete requires --slug", file=sys.stderr)
            sys.exit(1)
        deleted_dir = delete_member(base_dir, args.slug)
        print(f"Deleted group-friend skill: {deleted_dir}")
        return

    if args.action == "list-archetypes":
        print_archetype_list(archetypes_dir)
        return

    if args.action == "create-archetype":
        if not args.archetype:
            print("Error: create-archetype requires --archetype", file=sys.stderr)
            sys.exit(1)
        skill_dir = create_from_archetype(base_dir, archetypes_dir, args.archetype, args.slug)
        print(f"Created archetype skill: {skill_dir}")
        print(f"Trigger command: /{skill_dir.name}")
        return

    if args.action == "create":
        if not args.slug and not args.name:
            print("Error: create requires --slug or --name", file=sys.stderr)
            sys.exit(1)
        meta = read_json(Path(args.meta)) if args.meta else {}
        if args.name:
            meta["name"] = args.name
        slug = args.slug or slugify(meta.get("name", "qunyou"))
        skill_dir = create_skill(
            base_dir,
            slug,
            meta,
            read_optional(args.topic) or "",
            read_optional(args.interaction) or "",
            read_optional(args.persona) or "",
        )
        print(f"Created skill: {skill_dir}")
        print(f"Trigger command: /{slug}")
        return

    if not args.slug:
        print("Error: update requires --slug", file=sys.stderr)
        sys.exit(1)

    skill_dir = base_dir / args.slug
    if not skill_dir.exists():
        print(f"Error: skill directory not found: {skill_dir}", file=sys.stderr)
        sys.exit(1)

    new_version = update_skill(
        skill_dir,
        read_optional(args.topic_patch),
        read_optional(args.interaction_patch),
        read_optional(args.persona_patch),
    )
    print(f"Updated skill to {new_version}: {skill_dir}")


if __name__ == "__main__":
    main()
