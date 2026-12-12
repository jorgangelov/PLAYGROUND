---
trigger: always_on
description: "Strikte GitHub-Issue-, Branching-, PR-Traceability- und Conventional-Commit-Regeln für Anti_Play."
---

# GitHub-Issue → Branch → Pull-Request Workflow (Strikt)

Repository-Remote: `origin` (`https://github.com/jorgangelov/PLAYGROUND.git`), GitHub CLI: `gh`.

1. **Kein direktes Arbeiten auf `main`:**
   - Niemals direkt auf `main` entwickeln, committen oder ohne Freigabe mergen.
   - Prüfe vor Start den aktuellen Branch (`git branch --show-current`).

2. **Pflicht-Workflow für volle Traceability (`Issue ↔ Pull Request ↔ Branch`):**
   - **Schritt 1 – Issue lesen:** Analysiere zuerst das genannte GitHub-Issue über `gh issue view <nr> --comments`.
   - **Schritt 2 – Verknüpften Branch erstellen:** Erstelle den Branch direkt mit Issue-Verknüpfung auf GitHub:
     `gh issue develop <nr> --base main --name feat/<nr>-<kurzname> --checkout`
     *(bei Bugfixes `fix/<nr>-<kurzname>`, bei Setup/Doku `chore/<nr>-<kurzname>`).*
   - **Schritt 3 – Pull Request sofort verknüpfen:** Da GitHub für einen PR mindestens einen Commit-Unterschied zu `main` braucht, erstelle bei Bedarf einen initialen leeren Commit (`git commit --allow-empty -m "chore: start work on #<nr>"`), pushe den Branch (`git push -u origin <branch>`) und eröffne sofort einen Draft-PR mit `Closes #<nr>` im Body (`gh pr create --draft`). Damit sind Issue, PR und Branch von Anfang an verknüpft.
   - **Schritt 4 – Implementieren, testen & committen:** Setze die Änderungen um, prüfe `python -m unittest discover -s tests -v`, stage gezielt (keine `__pycache__/`, keine `~$*.docx`), committe mit Conventional Commit inkl. Issue-Bezug (`feat: ... (#<nr>)`) und pushe in den Branch.
   - **Schritt 5 – Abschluss, E-Mail & Rückmeldung:** Setze den PR nach grünem Testlauf auf Ready (`gh pr ready`), merge **nicht** eigenmächtig, sende dem Repository-Eigentümer eine Abschluss-E-Mail über das Gmail-Plugin (Empfänger aus `list_plugin_accounts` bzw. der lokalen Global-Regel `~/.gemini/config/rules/anti-play-notifications.md` – keine E-Mail-Adresse ins öffentliche Repo committen) und melde dem Nutzer im Chat fertig mit Issue-Nr., Branch-Name, PR-URL und Testergebnis.
