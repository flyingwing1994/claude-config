#!/usr/bin/env bash
# PreToolUse-hook (Read): blokkeert het in één keer lezen van grote tekstbestanden.
# Lezen met een regelbereik (limit) mag altijd. Bij twijfel laat de hook alles door.
# Grenzen aanpassen: LEAN_MAX_REGELS (standaard 300), LEAN_MAX_BYTES (standaard 60000).

SCOPE="${1:-global}"
# Repo-kopie doet niets als de globale hook op deze machine staat (voorkomt dubbel draaien).
if [ "$SCOPE" = "repo" ] && [ -f "$HOME/.claude/hooks/lees-check.sh" ]; then exit 0; fi

MAX_REGELS="${LEAN_MAX_REGELS:-300}"
MAX_BYTES="${LEAN_MAX_BYTES:-60000}"
INPUT="$(cat)"

# Regelbereik opgegeven -> toegestaan
if printf '%s' "$INPUT" | grep -q '"limit"[[:space:]]*:[[:space:]]*[0-9]'; then exit 0; fi

FILE="$(printf '%s' "$INPUT" | sed -n 's/.*"file_path"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n 1)"
[ -z "$FILE" ] && exit 0
# JSON-backslashes (Windows-paden) -> forward slashes
FILE="$(printf '%s' "$FILE" | sed 's#\\\\#/#g')"

case "${FILE,,}" in
  *.png|*.jpg|*.jpeg|*.gif|*.webp|*.bmp|*.pdf|*.ipynb) exit 0 ;;
esac
[ -f "$FILE" ] || exit 0

REGELS="$(wc -l < "$FILE" 2>/dev/null | tr -d '[:space:]')"
BYTES="$(wc -c < "$FILE" 2>/dev/null | tr -d '[:space:]')"
[ -z "$REGELS" ] && exit 0

if [ "$REGELS" -gt "$MAX_REGELS" ] || [ "${BYTES:-0}" -gt "$MAX_BYTES" ]; then
  echo "Lean-regel: $FILE is groot ($REGELS regels, $BYTES bytes). Zoek eerst met grep/rg en lees alleen een regelbereik (offset/limit). Is het hele bestand echt nodig? Vraag eerst akkoord en lees het dan in delen met offset/limit." >&2
  exit 2
fi
exit 0
