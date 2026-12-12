# Anti_Play – Projektregeln für Antigravity-Agenten

Dieses Repository (`Anti_Play`) ist ein Test-, Lern- und Spielwiese-Repository für:
- **Python 3.11** (CLI-Tools, `tkinter`-GUIs, `unittest`-Suites)
- **Web-Experimente** (z. B. Node.js, React, Next.js – sofern im Repo angelegt)
- **Dokument- & Office-Automatisierung** (z. B. `.docx`-Verarbeitung)

## Aktuelle Repository-Struktur

- `calculator.py` – Taschenrechner-Kernlogik und CLI
- `calculator_gui.py` – `tkinter`-Oberfläche (getrennt von der Kernlogik)
- `tests/` – `unittest`-Testsuite (`test_calculator.py`, `test_calculator_gui.py`)
- `.github/workflows/ci.yml` – GitHub Actions CI (`python -m unittest discover -s tests -v` unter Python 3.11)
- `AMAZON/` & `*.docx` – Dokument- und Automatisierungs-Artefakte

## Pflicht-Checks & Befehle

- **Python Unit-Tests (vor jedem Abschluss Pflicht):**
  ```powershell
  python -m unittest discover -s tests -v
  ```
- Änderungen an Python-Dateien gelten erst als abgeschlossen, wenn dieser Testlauf vollständig grün ist.

## Verbindliche Konventionen

1. **Sprache:**
   - Antworten, Erklärungen, Kommentare und Docstrings werden auf **Deutsch** verfasst.
   - Code-Bezeichner (Variablen, Funktionen, Klassen, Module, Dateinamen) sind auf **Englisch**.
2. **Git- & GitHub-Workflow (strikt, volle Traceability):**
   - **Niemals** direkt auf `main` entwickeln, committen oder eigenmächtig mergen.
   - Standard-Ablauf über GitHub-Issue → Branch → Pull Request:
     1. Issue auf GitHub prüfen (`gh issue view <nr> --comments`).
     2. Verknüpften Branch anlegen (`gh issue develop <nr> --base main --name feat/<nr>-<slug> --checkout`, bzw. `fix/<nr>-<slug>`).
     3. Branch mit initialem Commit pushen und **Draft-PR** mit `Closes #<nr>` anlegen (`gh pr create --draft`), damit die Traceability `Issue ↔ PR ↔ Branch` steht.
     4. Änderungen umsetzen, Tests ausführen (`python -m unittest discover -s tests -v`), mit Conventional Commit (`feat: ... (#<nr>)`) in den Branch committen & pushen.
     5. Draft-PR auf „Ready for Review“ setzen (`gh pr ready`), dem Nutzer eine E-Mail über das verbundene Gmail-Konto (Zieladresse aus lokaler Global-Regel bzw. `list_plugin_accounts`) senden und im Chat mit PR-Link, Branch, Issue und Testergebnis Bescheid geben.
3. **Architektur & Sauberkeit:**
   - Geschäftslogik von UI-Code trennen, damit Tests automatisiert und headless laufen.
   - Temporäre Dateien oder Office-Lock-Dateien (`~$*.docx`) respektieren und nicht committen.

## Weitere Konfigurationen

- Modulare Regeln unter `.agents/rules/` (`git-workflow.md`, `python-standards.md`, `web-nextjs.md`, `office-automation.md`)
- Wiederverwendbare Abläufe als Skills unter `.agents/skills/` (`run-tests`, `feature-branch-workflow`)
