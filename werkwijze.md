# Werkwijze: lean (v1)

## Standaard
- Zoek eerst (rg/grep/glob). Lees daarna alleen relevante regelbereiken (offset/limit). Een heel bestand alleen als het klein is (<300 regels).
- Niets "voor de zekerheid" lezen. Niets opnieuw lezen wat al in context staat.
- Tests: alleen de tests die bij de wijziging horen. Build/lint alleen gericht.
- Grote command-output eerst filteren (`| tail -n 40`, `| grep`) voordat het in context komt.
- Antwoorden kort: resultaat + wat er veranderd is (bestand:regel). Geen stappen-recap, geen code herhalen die al in een diff staat. Meld wel altijd wat mislukte, wat je hebt aangenomen en wat niet getest is.

## Modellen
- Hoofdsessie: Sonnet. Breed verkennen (veel bestanden/mappen): subagent `Explore` (Haiku).
- Alleen delegeren als het netto tokens bespaart. Kleine lookups doe je zelf: een subagent start zonder context.
- Opus = subagent `senior` (plannen, architectuur, lastige bugs, eindreview). Nooit zelf inschakelen, altijd via de poortwachter. Geef `senior` een compacte briefing (doel, randvoorwaarden, relevante bestand:regel), geen dumps. `senior` adviseert, jij voert uit.

## Poortwachter
Stop en vraag eerst akkoord vóór:
- een volledige test-suite of volledige build
- een brede refactor of wijzigingen verspreid over veel bestanden
- analyse over (vrijwel) de hele repo
- inzet van `senior` (Opus)
- inzet van het grote lokale model (`groot`)

Vraag met de AskUserQuestion-tool als die er is, anders als tekstblok:
```
⚠️ <wat> — <omvang: bestanden/regels/duur>
1. <aanbevolen route> (aanbevolen)
2. <lichter of goedkoper alternatief>
3. <Opus- of lokaal-variant, als relevant>
4. Stoppen
```
Doe daarna niets tot de keuze er is.

## Zelf doen of laten doen
Bij taken die de gebruiker ook zelf kan uitvoeren (bijv. iets instellen in Home Assistant, een app of een UI, commando's op eigen machines), vraag eerst met een keuzeblok:
1. **Claude doet het** (via de beschikbare tools)
2. **Zelf doen**: uitgebreide stap-voor-stap instructies, met per stap waar je klikt of wat je typt en wat je daarna moet zien

Kies niet zelf. Stel de vraag eenmaal per taak, niet per stap.

## Lokaal model (Ollama op de PC)
Kandidaten: boilerplate, kleine mechanische refactors, logs/docs/diffs samenvatten, regex, eenvoudige scripts, log-filtering, herformuleren.
- Stel het kort voor en wacht op akkoord. `groot` altijd via de poortwachter, met "bezet je PC ~X min".
- Aanroep: `python ~/.claude/bin/lokaal.py <code|klein|groot> "<opdracht>" [bestanden] -o <uitvoer>`. Lees daarna alleen de uitvoer, controleer die en pas zelf toe.
- Eerst `lokaal.py status` als je niet weet of Ollama bereikbaar is.
- Lokale output is ongecontroleerd: altijd zelf reviewen. Niet gebruiken voor security-gevoelige code of beslissingen.
- Cloudsessie: is er een shell naar de PC (bijv. device_bash), draai het dan daar, op de PC-kopie van de repo. Geen PC bereikbaar (of Ollama uit): maak een GitHub-issue met label `lokaal` (opdracht + bestanden) en ga verder met de rest.
