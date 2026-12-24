#!/usr/bin/env python3
"""Generate CodeBuddy plugin and marketplace manifests from .cursor-plugin/plugin.json.

CodeBuddy reads `.codebuddy-plugin/plugin.json` (and `.workbuddy-plugin/` or
`.claude-plugin/`), not the root `plugin.json` or `.cursor-plugin/plugin.json`.
Deriving both CodeBuddy files from `.cursor-plugin/plugin.json` keeps their
`version` values equal: CodeBuddy keys its plugin cache by version, so a stale
version leaves installed users on an old copy.

Run from the repo root after syncing or changing `.cursor-plugin/plugin.json`:
  python3 mirror-assets/codebuddy-manifest.py
With --check, changes nothing and exits 1 if either file is missing or stale.
"""

import json
import pathlib
import sys

PLUGIN_FIELDS = (
    "name",
    "version",
    "description",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
    "skills",
    "agents",
)


def render(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def build(source: dict) -> dict[str, str]:
    missing = [key for key in ("name", "version", "description") if key not in source]
    if missing:
        sys.exit(f".cursor-plugin/plugin.json is missing: {', '.join(missing)}")
    plugin = {key: source[key] for key in PLUGIN_FIELDS if key in source}
    author_name = (plugin.get("author") or {}).get("name", plugin["name"])
    marketplace = {
        "name": plugin["name"],
        "owner": {"name": author_name},
        "plugins": [
            {
                "name": plugin["name"],
                "source": "./",
                "description": plugin["description"],
                "version": plugin["version"],
            }
        ],
    }
    return {
        ".codebuddy-plugin/plugin.json": render(plugin),
        ".codebuddy-plugin/marketplace.json": render(marketplace),
    }


def main() -> int:
    check = "--check" in sys.argv[1:]
    cursor_manifest = pathlib.Path(".cursor-plugin/plugin.json")
    if not cursor_manifest.is_file():
        sys.exit("Run this from the repo root.")
    source = json.loads(cursor_manifest.read_text(encoding="utf-8"))
    stale = []
    for rel, body in build(source).items():
        path = pathlib.Path(rel)
        current = path.read_text(encoding="utf-8") if path.is_file() else None
        if current == body:
            continue
        stale.append(path)
        if not check:
            path.parent.mkdir(exist_ok=True)
            path.write_text(body, encoding="utf-8")
    for path in stale:
        print(f"{'stale' if check else 'updated'}: {path}")
    print(f"2 CodeBuddy manifests, {len(stale)} {'stale' if check else 'changed'}.")
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
