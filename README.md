# Wasserski-Spiel

Ein Desktop-Spiel, bei dem du als Wasserskiläufer erscheinst und zufällig erscheinenden Gegenständen ausweichen musst.

## Installation

1. Python installieren (falls noch nicht vorhanden):
   https://www.python.org/downloads/

2. Pygame installieren:
   ```
   pip install pygame
   ```

## Spiel starten

```
python wasserski.py
```

## Steuerung

- **Pfeiltasten LINKS/RECHTS**: Spieler bewegen
- **R**: Neustart nach Game Over
- **Q**: Spiel beenden

## Spielregeln

- Weiche den Gegenständen (Stiefel, Bojen, Fässer) aus
- Triffst du einen Gegenstand, verlierst du ein Leben
- Du hast **3 Leben**
- Erreiche **1500 Punkte** um zu gewinnen
- Die Gegenstände werden schneller, je höher dein Punktestand ist
- Verschiedene Schwierigkeitsstufen (1-5)
