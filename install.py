#!/usr/bin/env python3
"""Installeer de lean-werkwijze.

  python install.py global        op je PC: ~/.claude (regels, agents, hook, lokaal-script)
  python install.py repo <pad>    in een repo: .claude/ (voor cloudsessies), zonder CLAUDE.md aan te raken

Opnieuw draaien = bijwerken. Bestaande settings.json wordt samengevoegd (backup: .bak).
"""
import json
import pathlib
import shutil
import sys

BRON = pathlib.Path(__file__).resolve().parent
IMPORT_REGEL = "@~/.claude/werkwijze.md"


def kopieer(bron, doel):
    doel.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(bron, doel)
    print("  ", doel)


def voeg_hook_toe(hooks, event, matcher, command):
    lijst = hooks.setdefault(event, [])
    for groep in lijst:
        if any(h.get("command") == command for h in groep.get("hooks", [])):
            return
    groep = {"hooks": [{"type": "command", "command": command}]}
    if matcher:
        groep = {"matcher": matcher, **groep}
    lijst.append(groep)


def merge_settings(pad, read_cmd, start_cmd=None):
    data = {}
    if pad.exists():
        shutil.copyfile(pad, pad.with_suffix(".json.bak"))
        data = json.loads(pad.read_text(encoding="utf-8") or "{}")
    if "model" not in data:
        data["model"] = "sonnet"
    elif data["model"] != "sonnet":
        print(f"   let op: model staat op '{data['model']}', niet aangepast (standaard is sonnet)")
    hooks = data.setdefault("hooks", {})
    voeg_hook_toe(hooks, "PreToolUse", "Read", read_cmd)
    if start_cmd:
        voeg_hook_toe(hooks, "SessionStart", None, start_cmd)
    pad.parent.mkdir(parents=True, exist_ok=True)
    pad.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("  ", pad, "(samengevoegd)")


def globaal():
    doel = pathlib.Path.home() / ".claude"
    print("Globaal ->", doel)
    kopieer(BRON / "werkwijze.md", doel / "werkwijze.md")
    for a in (BRON / "agents").glob("*.md"):
        kopieer(a, doel / "agents" / a.name)
    kopieer(BRON / "hooks" / "lees-check.sh", doel / "hooks" / "lees-check.sh")
    kopieer(BRON / "bin" / "lokaal.py", doel / "bin" / "lokaal.py")

    claude_md = doel / "CLAUDE.md"
    tekst = claude_md.read_text(encoding="utf-8") if claude_md.exists() else ""
    if IMPORT_REGEL not in tekst:
        claude_md.write_text((tekst.rstrip() + "\n\n" if tekst.strip() else "") + IMPORT_REGEL + "\n", encoding="utf-8")
        print("  ", claude_md, "(importregel toegevoegd)")
    merge_settings(doel / "settings.json", 'bash "$HOME/.claude/hooks/lees-check.sh" global')
    print("Klaar. Test: python ~/.claude/bin/lokaal.py status")


def repo(pad):
    root = pathlib.Path(pad).resolve()
    if not (root / ".git").exists():
        sys.exit(f"Geen git-repo: {root}")
    doel = root / ".claude"
    print("Repo ->", doel)
    kopieer(BRON / "werkwijze.md", doel / "werkwijze.md")
    for a in (BRON / "agents").glob("*.md"):
        kopieer(a, doel / "agents" / a.name)
    for h in ("lees-check.sh", "sessie-start.sh"):
        kopieer(BRON / "hooks" / h, doel / "hooks" / h)
    merge_settings(
        doel / "settings.json",
        'bash "${CLAUDE_PROJECT_DIR}/.claude/hooks/lees-check.sh" repo',
        'bash "${CLAUDE_PROJECT_DIR}/.claude/hooks/sessie-start.sh"',
    )
    gi = root / ".gitignore"
    regels = gi.read_text(encoding="utf-8").splitlines() if gi.exists() else []
    if ".lokaal/" not in regels:
        gi.write_text("\n".join(regels + [".lokaal/"]).lstrip("\n") + "\n", encoding="utf-8")
        print("  ", gi, "(.lokaal/ toegevoegd)")
    print("Klaar. Commit .claude/ en .gitignore.")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "global":
        globaal()
    elif len(sys.argv) >= 3 and sys.argv[1] == "repo":
        repo(sys.argv[2])
    else:
        sys.exit(__doc__)
