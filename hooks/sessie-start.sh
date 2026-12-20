#!/usr/bin/env bash
# SessionStart-hook (repo): laadt de werkwijze alleen als de globale versie ontbreekt,
# dus in cloudsessies. Lokaal laadt ~/.claude/CLAUDE.md hem al (niet dubbel betalen).
[ -f "$HOME/.claude/werkwijze.md" ] && exit 0
cat "${CLAUDE_PROJECT_DIR:-.}/.claude/werkwijze.md" 2>/dev/null
exit 0
