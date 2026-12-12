---
name: feature-branch-workflow
description: >-
  Execute the full GitHub traceability workflow for Anti_Play: inspect a GitHub
  issue, create a linked branch, open a linked Draft Pull Request, commit
  verified changes, and notify the user when ready for review. Use this skill
  whenever the user references a GitHub issue or asks to implement a task in Anti_Play.
---

# GitHub-Issue → Branch → PR Workflow (Anti_Play)

Dieser Skill bildet den End-to-End-Workflow mit voller Traceability (`Issue ↔ Pull Request ↔ Branch`) über die GitHub CLI (`gh`) ab.

## Schritte

1. **GitHub-Issue prüfen:**
   ```powershell
   gh issue view <nr> --comments
   ```
   - Lies Titel, Beschreibung, Akzeptanzkriterien und Kommentare vollständig.
   - Falls keine Issue-Nummer genannt wurde, prüfe offene Issues mit `gh issue list` und frage bei Unklarheit kurz nach.
   - **Standardfall:** Der Nutzer legt Issues selbst an und beauftragt anschließend die Umsetzung.
   - **Vorschlagen erlaubt, Anlegen nur nach Freigabe:** Du darfst dem Nutzer vorschlagen, ein neues GitHub-Issue anzulegen, darfst aber **niemals** eigenständig ein Issue erstellen (`gh issue create`), ohne vorher nachzufragen und eine ausdrückliche Freigabe abzuwarten.

2. **Passenden Branch mit Issue-Verknüpfung erstellen:**
   - Stelle sicher, dass `main` aktuell ist (`git checkout main; git pull --ff-only`).
   - Erstelle einen direkt mit dem Issue verknüpften Branch (Präfix `feat/`, `fix/` oder `chore/`):
     ```powershell
     gh issue develop <nr> --base main --name feat/<nr>-<kurzname> --checkout
     ```

3. **Branch pushen & verknüpften Pull Request (Draft) anlegen:**
   - GitHub benötigt für einen PR mindestens einen Commit ahead of `main`. Falls noch kein Code-Commit existiert:
     ```powershell
     git commit --allow-empty -m "chore: start work on #<nr>"
     git push -u origin feat/<nr>-<kurzname>
     ```
   - Erstelle den Draft-PR mit automatischer Issue-Verknüpfung (`Closes #<nr>`):
     ```powershell
     gh pr create --draft --base main --head feat/<nr>-<kurzname> --title "<typ>: <kurze beschreibung> (#<nr>)" --body "Closes #<nr>`n`nArbeitsstand wird in diesem Branch umgesetzt."
     ```
   - Damit existiert ab sofort die vollständige Traceability: **Issue ↔ Pull Request ↔ Branch**.

4. **Änderungen umsetzen, testen & in den Branch committen:**
   - Implementiere die Anforderungen aus dem Issue gemäß den Projektregeln (`python-standards.md`, `web-nextjs.md`, `office-automation.md`).
   - Führe den Pflicht-Testlauf über den Skill `run-tests` aus:
     ```powershell
     python -m unittest discover -s tests -v
     ```
   - Prüfe `git status -sb` und `git diff`, stage nur beabsichtigte Dateien, committe im Conventional-Commit-Format und pushe in den Branch:
     ```powershell
     git add <dateien>
     git commit -m "feat: <englische zusammenfassung> (#<nr>)"
     git push
     ```

5. **PR finalisieren & Bescheid sagen:**
   - Aktualisiere die PR-Beschreibung mit einer kurzen Zusammenfassung der Änderungen und Tests und setze den PR auf „Ready for Review“:
     ```powershell
     gh pr edit --body "Closes #<nr>`n`n## Änderungen`n- ...`n`n## Tests`n- python -m unittest discover -s tests -v (grün)"
     gh pr ready
     ```
   - **Nicht** eigenmächtig auf `main` mergen und **keine** automatische E-Mail-Benachrichtigung senden.
   - Melde dem Nutzer im Chat den Abschluss inklusive:
     - Issue-Nummer / -Link
     - Branch-Name
     - Pull-Request-URL
     - Ergebnis der ausgeführten Tests
