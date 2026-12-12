---
trigger: model_decision
description: "Anwenden, wenn im Repository Node.js-, TypeScript-, React- oder Next.js-Code oder Web-Projekte erstellt, erweitert oder getestet werden."
---

# Web-, Node.js- & Next.js-Richtlinien

1. **Projekt-Isolierung:**
   - Lege Web-/Node.js-/Next.js-Experimente sauber in einem eigenen Unterordner mit eigener `package.json` ab, damit der Python-Root unberührt bleibt.
   - Ergänze bei Bedarf passende Einträge in `.gitignore` (`node_modules/`, `.next/`, `dist/`, `.env*.local`).
2. **Sprache & Code-Qualität:**
   - Code-Bezeichner (Komponenten, Hooks, Typen, Routen) auf **Englisch**, Kommentare/Doku auf **Deutsch** (sofern keine andere Projektsprache vorgegeben ist).
   - Bevorzuge TypeScript für neue Next.js-/React-Projekte.
3. **Verifikation:**
   - Prüfe vor Abschluss die im jeweiligen Subprojekt definierten Skripte (z. B. `npm run lint`, `npm test`, `npm run build`).
   - Stelle sicher, dass die bestehende Python-CI (`.github/workflows/ci.yml`) dadurch nicht bricht.
