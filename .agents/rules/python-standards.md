---
trigger: glob
globs: "*.py, tests/*.py"
description: "Python-3.11-Standards, Sprachkonventionen und Pflicht-Testlauf für Python-Dateien."
---

# Python-Standards (Anti_Play)

1. **Laufzeit & Abhängigkeiten:**
   - Zielversion ist **Python 3.11** (wie in `.github/workflows/ci.yml`).
   - Bevorzuge die Python-Standardbibliothek (`unittest`, `tkinter`, `pathlib`, `zipfile` usw.), bevor externe Pakete eingeführt werden.
2. **Sprache & Stil:**
   - Alle Code-Bezeichner (Funktionen, Klassen, Variablen, Dateinamen) auf **Englisch**.
   - Docstrings und nicht-offensichtliche Inline-Kommentare (*warum*, nicht *was*) auf **Deutsch**.
   - Type Hints für neue Funktionssignaturen verwenden (analog zu `calculator.py`).
3. **Trennung von Logik und GUI:**
   - Halte Berechnungs-/Fachlogik (z. B. `calculator.py`) getrennt von UI-Code (z. B. `calculator_gui.py`), damit Unit-Tests zuverlässig laufen.
4. **Verifikation (Pflicht):**
   - Führe nach jeder Änderung an Python- oder Testdateien zwingend aus:
     `python -m unittest discover -s tests -v`
   - Schließe Aufgaben nur ab, wenn alle Tests ohne Fehler und ohne übersprungene Assertions bestehen.
