#!/usr/bin/env python3
"""lokaal: stuur simpel of repetitief werk naar het lokale Ollama-model.

Gebruik:
  lokaal.py status                          bereikbaar? welke modellen staan er / zijn geladen?
  lokaal.py vrij                            haal alle geladen modellen uit het geheugen
  lokaal.py <code|klein|groot> "opdracht" [bestand ...] [-o uitvoer] [--stdin]

  code   codermodel (boilerplate, kleine refactors, regex, scripts)
  klein  snel model (samenvatten, logs filteren, herformuleren)
  groot  groot MoE-model, deels in RAM: trager en bezet GPU+CPU; na elke klus vrijgegeven

Uitvoer gaat naar een bestand; op stdout komt alleen één statusregel.
Instellen via omgevingsvariabelen: LOKAAL_HOST, LOKAAL_CODE, LOKAAL_KLEIN, LOKAAL_GROOT, LOKAAL_CTX.
Alleen standaardbibliotheek, werkt op Windows en Linux.
"""
import argparse
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

HOST = os.environ.get("LOKAAL_HOST", "http://localhost:11434").rstrip("/")
MODELLEN = {
    "code": os.environ.get("LOKAAL_CODE", "qwen2.5-coder:14b"),
    "klein": os.environ.get("LOKAAL_KLEIN", "qwen3.5:9b"),
    "groot": os.environ.get("LOKAAL_GROOT", "qwen3-coder:30b"),
}
# Hoe lang een model geladen blijft na de aanroep. groot: direct vrijgeven.
KEEP_ALIVE = {"code": "5m", "klein": "5m", "groot": 0}
# Contextlengte: 8k voor het codermodel houdt het binnen 12 GB VRAM.
CTX_STANDAARD = {"code": 8192, "klein": 16384, "groot": 16384}
MAX_INVOER_TEKENS = 200_000
SYSTEEM = (
    "Je bent een uitvoerende assistent. Lever alleen het gevraagde resultaat, "
    "zonder inleiding of uitleg. Bij code: alleen de code. Volg de opdracht letterlijk."
)


def api(pad, data=None, timeout=900):
    req = urllib.request.Request(
        HOST + pad,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def status():
    try:
        tags = api("/api/tags", timeout=5)
        ps = api("/api/ps", timeout=5)
    except (urllib.error.URLError, OSError) as e:
        print(f"NIET BEREIKBAAR: Ollama op {HOST} ({e}). Start Ollama of maak een issue met label 'lokaal'.")
        return 3
    aanwezig = {m["name"] for m in tags.get("models", [])}
    for rol, naam in MODELLEN.items():
        print(f"{rol:6} {naam:28} {'ok' if naam in aanwezig else 'ONTBREEKT (ollama pull ' + naam + ')'}")
    geladen = [f"{m['name']} ({m.get('size_vram', 0) // 2**20} MB VRAM)" for m in ps.get("models", [])]
    print("geladen:", ", ".join(geladen) if geladen else "niets")
    return 0


def vrij():
    try:
        for m in api("/api/ps", timeout=5).get("models", []):
            api("/api/generate", {"model": m["name"], "keep_alive": 0}, timeout=30)
            print("vrijgegeven:", m["name"])
    except (urllib.error.URLError, OSError) as e:
        print(f"NIET BEREIKBAAR: {e}")
        return 3
    return 0


def bouw_invoer(opdracht, bestanden, stdin):
    delen = [opdracht]
    for b in bestanden:
        p = pathlib.Path(b)
        delen.append(f"\n--- BESTAND: {p.as_posix()} ---\n{p.read_text(encoding='utf-8', errors='replace')}")
    if stdin:
        delen.append("\n--- INVOER (stdin) ---\n" + sys.stdin.read())
    tekst = "\n".join(delen)
    if len(tekst) > MAX_INVOER_TEKENS:
        sys.exit(f"TE GROOT: {len(tekst)} tekens (max {MAX_INVOER_TEKENS}). Splits de klus op.")
    return tekst


def draai(rol, opdracht, bestanden, uitvoer, stdin):
    model = MODELLEN[rol]
    ctx = int(os.environ.get("LOKAAL_CTX", CTX_STANDAARD[rol]))
    verzoek = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEEM},
            {"role": "user", "content": bouw_invoer(opdracht, bestanden, stdin)},
        ],
        "stream": False,
        "think": False,
        "keep_alive": KEEP_ALIVE[rol],
        "options": {"num_ctx": ctx, "temperature": 0.2},
    }
    start = time.time()
    try:
        try:
            antwoord = api("/api/chat", verzoek)
        except urllib.error.HTTPError as e:
            if e.code != 400:
                raise
            verzoek.pop("think")  # model kent geen 'think'-optie
            antwoord = api("/api/chat", verzoek)
    except (urllib.error.URLError, OSError) as e:
        print(f"NIET BEREIKBAAR of fout: {e}. Maak een issue met label 'lokaal'.")
        return 3

    tekst = antwoord.get("message", {}).get("content", "")
    tekst = re.sub(r"<think>.*?</think>\s*", "", tekst, flags=re.S).strip() + "\n"
    if uitvoer:
        doel = pathlib.Path(uitvoer)
    else:
        doel = pathlib.Path(".lokaal") / f"{rol}-{time.strftime('%Y%m%d-%H%M%S')}.md"
    doel.parent.mkdir(parents=True, exist_ok=True)
    doel.write_text(tekst, encoding="utf-8")

    duur = time.time() - start
    tok_in = antwoord.get("prompt_eval_count", 0)
    tok_uit = antwoord.get("eval_count", 0)
    afgekapt = "  LET OP: invoer mogelijk afgekapt (verhoog LOKAAL_CTX of splits op)" if tok_in >= ctx else ""
    print(f"OK {rol} {model} · {duur:.0f}s · {tok_in}+{tok_uit} tokens lokaal · "
          f"{tekst.count(chr(10))} regels -> {doel.as_posix()}{afgekapt}")
    return 0


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("status", "vrij"):
        return status() if sys.argv[1] == "status" else vrij()
    ap = argparse.ArgumentParser(description="Simpel werk naar het lokale model.")
    ap.add_argument("rol", choices=MODELLEN.keys())
    ap.add_argument("opdracht")
    ap.add_argument("bestanden", nargs="*")
    ap.add_argument("-o", "--uitvoer")
    ap.add_argument("--stdin", action="store_true", help="lees extra invoer van stdin (bijv. een log)")
    a = ap.parse_args()
    return draai(a.rol, a.opdracht, a.bestanden, a.uitvoer, a.stdin)


if __name__ == "__main__":
    sys.exit(main())
