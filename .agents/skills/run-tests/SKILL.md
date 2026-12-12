---
name: run-tests
description: >-
  Run and verify the Anti_Play unit test suite with CI parity. Use this skill
  whenever verifying Python changes, debugging test failures, or performing the
  required pre-completion test check before committing or opening a pull request.
---

# Unit-Tests ausführen & verifizieren (Anti_Play)

Dieser Skill stellt sicher, dass alle Änderungen lokal exakt so geprüft werden wie in der GitHub-Actions-CI (`.github/workflows/ci.yml`).

## Schritte

1. **Testsuite im Repository-Root ausführen:**
   ```powershell
   python -m unittest discover -s tests -v
   ```
2. **Ergebnis prüfen:**
   - Alle Tests (aktuell u. a. `tests/test_calculator.py` und `tests/test_calculator_gui.py`) müssen mit `OK` durchlaufen.
   - Keine Tests überspringen (`skipped`) und keine Assertions abschwächen.
3. **Bei Fehlern (z. B. GUI-/Display-Themen):**
   - Prüfe, ob Logik fälschlich in die `tkinter`-Schicht gerutscht ist, statt testbar in `calculator.py` (oder einem reinen Logik-Modul) zu liegen.
   - Behebe die Ursache, nicht nur das Symptom, und führe Schritt 1 erneut aus.
4. **Falls Web-/Node-Subprojekte existieren:**
   - Führe zusätzlich die dortigen Checks (`npm test`, `npm run lint`, `npm run build`) im jeweiligen Subprojekt-Ordner aus.
