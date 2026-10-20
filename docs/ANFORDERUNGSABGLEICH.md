# Abgleich mit den Moodle-Anforderungen

Quelle: Organisationsfolien HS26 und Bewertungsraster
`DAENG_LNW1_2_Bewertungsraster_Projekte_2026.xlsx`, Blatt `LN1_Gruppe 1`.
Die Zahlen 2 in der Vorlage sind vorausgefüllte Beispielwerte, keine Projektbewertung.
Dieses Dokument vergibt keine eigene Note.

## Fünf bewertete Inhaltsbereiche

| Bereich | Nachweis |
|---|---|
| Konzeptionalisierung | Notebook 1–3: Problem, fiktiver Nutzer, Nutzen, F1–F3, H1/H2, Methoden und Grenzen |
| Entwurf Lebenszyklus | Notebook 4: alle Phasen, Datenfluss, Unterströmungen, aktueller und geplanter Stand |
| Ingestion | Notebook 6 und `src/pipeline.py`: Quelle, Rohsnapshot, Hash, Download, Schema- und Einheitenprüfung |
| Storage | Notebook 7, `sql/schema.sql`, `data/processed/electricity.sqlite`: Evaluation, Wahl und Implementation |
| Transformation Teil 1 | Notebook 6 und 8–11: Zeitbehandlung, Qualitätsregeln, Kennzahlen, Hypothesentests, erste Interpretation |
| Beantwortung der Forschungsfragen | Notebook 9–10: numerische Antworten, Modellannahmen und Limitationen |

## Neun Kriterien über alle Bereiche

| Kriterium | Konkreter Nachweis / Grenze |
|---|---|
| Kohärenz | Jede Forschungsfrage nutzt dieselbe definierte Zielgrösse und wird mit passenden Aggregationen beantwortet |
| Vollständigkeit | Anforderungen in obiger Matrix; ausführbare Artefakte, Daten und Präsentation liegen bei |
| Skalierbarkeit | Modularer Aufbau, Index, deklarierter Weg zu Jahresparametrisierung/PostgreSQL. Kein ungemessener Leistungsvorteil behauptet |
| Fachlichkeit | kWh vs. MW, Regelblock vs. Landesgrenze, lokale Intervallenden und UTC, Zeitabhängigkeit in Tests |
| Funktionalität | Pipeline, SQLite, Notebook und konkrete Integritätstests ausführbar |
| Objektivität | Hypothesen, Effektgrössen, Unsicherheiten und Grenzen dokumentiert, keine Kausalbehauptung |
| Originalität | Projektspezifischer Schwerpunkt auf Zeitumstellung und Sensitivität gegenüber End-/Gesamtverbrauch. Keine neue Methode beansprucht |
| Signifikanz | Inhaltlich verständliche Unterschiede in MW und Prozent. Statistische Signifikanz zusätzlich und mit Modellgrenzen |
| Eigenständigkeit | Quellen und KI-Nutzung offengelegt. Tatsächliches Verständnis und individuelle Beiträge muss die Gruppe im Kolloquium selbst zeigen |

## Abgabe und Referat

Kommentierte `.py`-Dateien und `.ipynb`, Rohdaten, SQLite und Präsentationsdateien
sind enthalten. Teil 1 wird als eingefrorener GitHub-Branch eingereicht.
Moodle erhält nur den Branch-Link. Die geplante Präsentation umfasst 15 Minuten,
gefolgt von 7 Minuten Diskussion. Der Team-Leitfaden schlägt drei gleich lange
Präsentationsanteile vor, ohne diese als tatsächlich geleistete Arbeit auszugeben.
