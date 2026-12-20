# claude-config

Globale, token-zuinige werkwijze voor al mijn Claude-projecten: lokaal (Claude Code op de PC) en in de cloud.

| Onderdeel | Wat het doet |
|---|---|
| `werkwijze.md` | De regels: lean standaard, modelverdeling, poortwachter, zelf doen of laten doen, lokaal model |
| `agents/Explore.md` | Verkennen op Haiku (overschrijft de ingebouwde Explore) |
| `agents/senior.md` | Opus als senior, alleen na akkoord via het keuzeblok |
| `hooks/lees-check.sh` | Blokkeert het in één keer lezen van grote bestanden (>300 regels of >60 KB) |
| `hooks/sessie-start.sh` | Laadt de regels in cloudsessies (lokaal komen ze al uit `~/.claude/CLAUDE.md`) |
| `bin/lokaal.py` | Stuurt simpel werk naar Ollama op de PC; uitvoer naar een bestand |
| `install.py` | `global` voor de PC, `repo <pad>` voor een repo |
| `SETUP-PROMPT.md` | Prompt om een repo in te richten, lokaal of in de cloud |
| `PROJECT-INSTRUCTIES.md` | Lichte variant voor claude.ai-Projects |

## Modelverdeling
- **Sonnet**: hoofdsessie (staat als `model` in settings).
- **Haiku**: brede verkenning via `Explore`.
- **Opus**: `senior`, alleen via het poortwachter-keuzeblok.
- **Lokaal**: `code` (qwen2.5-coder:14b), `klein` (qwen3.5:9b), `groot` op afroep (qwen3-coder:30b, MoE, deels in RAM, direct vrijgegeven).

## Aanpassen
- Grenzen van de hook: omgevingsvariabelen `LEAN_MAX_REGELS`, `LEAN_MAX_BYTES`.
- Andere lokale modellen: `LOKAAL_CODE`, `LOKAAL_KLEIN`, `LOKAAL_GROOT` (bijv. `setx LOKAAL_KLEIN gemma4:12b`), context via `LOKAAL_CTX`.
- Regels wijzigen: pas `werkwijze.md` aan, draai `python install.py global` en de setup-prompt per repo opnieuw.

## Beperkingen
- In cloud-threads binnen een Claude-project worden hooks en `.claude/settings.json` van de repo niet gelezen. Gebruik daar `PROJECT-INSTRUCTIES.md`.
- In de cloud bestaat `lokaal.py` alleen via een shell naar de PC; anders wordt het een issue met label `lokaal`.
- Lokale modeltags veranderen snel. `lokaal.py status` laat zien welke ontbreken.
