# Setup-prompt per project

Plak dit in een (nieuwe of bestaande) Claude Code-sessie in de repo, lokaal of in de cloud:

```
Installeer de lean-werkwijze in deze repo. Lees verder niets uit claude-config.
1. git clone --depth 1 https://github.com/flyingwing1994/claude-config /tmp/claude-config
   (bestaat de map al: git -C /tmp/claude-config pull)
2. python3 /tmp/claude-config/install.py repo .   (lukt python3 niet: python)
3. Laat alleen de uitvoer van het script zien. Maak branch chore/lean-werkwijze,
   commit .claude/ en .gitignore en open een PR volgens de normale workflow.
De regels gelden vanaf de volgende sessie in deze repo.
```

Bijwerken na een wijziging in claude-config: dezelfde prompt opnieuw.
