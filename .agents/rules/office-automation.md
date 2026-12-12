---
trigger: model_decision
description: "Anwenden, wenn Word-Dokumente (.docx) oder andere Office- und Automatisierungs-Dateien erzeugt, bearbeitet oder ausgewertet werden."
---

# Dokument- & Office-Automatisierung (.docx)

1. **Sichere Bearbeitung von `.docx`-Dateien:**
   - Behandle `.docx`-Dateien als OpenXML-ZIP-Archive (z. B. über Python `zipfile` / `xml.etree.ElementTree`), wenn Medien ersetzt oder Inhalte automatisiert ausgelesen werden.
   - Erhalte bestehende XML-Strukturen, Styles und Formatierungen, sofern kein vollständiger Neuaufbau gewünscht ist.
   - Ignoriere Word-Lock-Dateien (`~$*.docx`); diese dürfen nicht bearbeitet oder versioniert werden.
2. **Reproduzierbarkeit:**
   - Wenn komplexe Extraktionen, Konvertierungen oder Dokument-Generierungen wiederholbar sein sollen, bevorzuge saubere Python-Skripte mit klaren Eingabe-/Ausgabepfaden.
   - Lege generierte Ausgaben oder extrahierte Assets geordnet in passenden Unterordnern ab und überschreibe Quelldokumente nur nach klarer Anforderung.
