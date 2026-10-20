# Stromverbrauch im Regelblock Schweiz 2024

**Data Engineering HS26, ZHAW – Projektarbeit Teil 1, Gruppe 8**  
Erik Rutzer · Kashif Ahmed · Hebert Ordonez Rangel

## Einstieg

- **Ausgeführte Analyse:** `notebooks/01_Stromverbrauch_Teil1.ipynb`
- **Lesefassung ohne Jupyter:** `notebooks/01_Stromverbrauch_Teil1.html`
- **Präsentation:** `presentation/Stromverbrauch_Teil1.pptx` und PDF
- **Sprechernotizen:** in der PPTX, zusätzlich `presentation/SPRECHNOTIZEN.md`
- **Projektbericht:** `docs/PROJEKTBERICHT.md`
- **Bewertungsabgleich:** `docs/ANFORDERUNGSABGLEICH.md`
- **KI-Nutzung:** `KI_NUTZUNG.md`

Das Projekt untersucht Wochentags-, Tageszeit- und saisonale Muster des
Endverbrauchs im Regelblock Schweiz. Es implementiert eine lokale Batch-Pipeline,
eine SQLite-Datenbank und initiale Analyse/Bereinigung. Das Dashboard ist für
Teil 2 geplant und wird hier nicht als bereits implementiert dargestellt.

## Schnellstart unter Windows / VS Code

1. Den gesamten ZIP-Inhalt entpacken. In VS Code **Datei → Ordner öffnen** und
   den Ordner mit dieser README wählen. Rohdaten und `src` müssen zusammenbleiben.
2. Python 3.12 sowie die VS-Code-Erweiterungen **Python** und **Jupyter** verwenden.
3. Im VS-Code-Terminal (PowerShell) folgende Befehle ausführen:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_all.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

4. Notebook öffnen, oben **Kernel auswählen**, dann den Interpreter
   `.venv\Scripts\python.exe` wählen. **Restart → Run All** ausführen.
5. Wer Anaconda nutzt, kann alternativ eine Python-3.12-Umgebung anlegen,
   dort `python -m pip install -r requirements.txt` ausführen und diesen Kernel wählen.

Die Installation lädt Python-Pakete. Danach ist keine Netzwerkverbindung nötig,
solange die beigelegte Rohdatei vorhanden ist. Kein GitHub-, Cloud- oder
Datenbankkonto ist zur Berechnung erforderlich.

Linux/macOS: `python3 -m venv .venv`, danach `.venv/bin/python` anstelle des
Windows-Pfads verwenden. Der ausgelieferte Stand wurde unter Linux/Python 3.12
ausgeführt. Die Windows-Anleitung verwendet portable Pfade, wurde jedoch nicht
auf dem persönlichen Windows-Rechner der Gruppe getestet. Die Notebook-Zellen wurden
sequenziell in einer frischen IPython-Sitzung ausgeführt und die Ausgaben gespeichert.
Ein separater Jupyter-Kernelprozess konnte in der Erstellungsumgebung wegen gesperrter
lokaler Socket-Verbindungen nicht gestartet werden. Ein Test in der persönlichen
VS-Code-/Jupyter-Oberfläche steht daher noch aus.

## Dateien und Datenfluss

| Pfad | Inhalt |
|---|---|
| `data/raw/` | Unveränderte Swissgrid-XLSX und Herkunftsmanifest mit SHA-256 |
| `src/pipeline.py` | Download bei Bedarf, Validierung, Zeitbehandlung, Speicherung |
| `sql/schema.sql` | Tabellen, Constraints, Indizes und Tages-View |
| `data/processed/` | SQLite-Datenbank und CSV der aufbereiteten Messungen |
| `src/analysis.py` | Aggregationen, explorative Hypothesentests und Grafiken |
| `results/` | Berechnete Tabellen, Kennzahlen, Qualitätsbericht und Abbildungen |
| `tests/` | Fachliche Konsistenz- und Integritätstests |
| `docs/` | Bericht, Quellen, Datenwörterbuch und Anforderungsabgleich |

**Einheiten:** Original kWh je Viertelstunde. Mittlere Leistung in MW = kWh × 4 / 1000.
Energie wird summiert. Für Zeitfenstervergleiche dient die mittlere Leistung.
Die Quellzeit ist das Intervallende. Kalendermerkmale beziehen sich auf den Beginn
des Intervalls in Europe/Zurich. Der eindeutige Datenbankschlüssel steht in UTC.

**Idempotenz:** Wiederholte Läufe erzeugen dieselben Fachdaten und Ergebnisse.
Die Datenbank wird kontrolliert neu aufgebaut. Der Hash verhindert unbemerkte
Änderungen am Rohdatensnapshot. Erstellungszeitpunkte der Dateien können variieren.

## Ergebnisse

Alle verbindlichen Werte stehen im ausgeführten Notebook und in `results/summary.json`.
Die Jahresdaten enthalten 35'136 Intervalle und 366 Tage. Endverbrauch und
Gesamtverbrauch werden ausdrücklich unterschieden. Die statistischen Tests sind
explorativ und setzen zeitliche Modellannahmen voraus. Die Analyse beweist keine
kausalen Effekte von Arbeit, Temperatur oder Preisen.

## GitHub-Abgabe

Abgabe Teil 1: **27.10.2026, 23:59 Uhr**. Dieses Paket enthält alle lokalen Dateien.
Es wurde dadurch noch kein Repository erstellt und nichts in Moodle eingereicht.

1. Gemeinsames Repository anlegen oder vorhandenes verwenden.
2. Inhalt dieses Projektordners in die Repository-Wurzel übernehmen.
3. Bei privatem Repository beide Prüfenden hinzufügen: **MariaPelli** und **vp-82**.
4. Dateien committen, dann einen Abgabe-Branch erzeugen, z. B. `abgabe-teil1`.
5. Direkten Branch-Link im [Abgabefeld Gruppe 8](https://moodle.zhaw.ch/mod/assign/view.php?id=2156707) hinterlegen.
6. Diesen Branch nach Einreichung nicht verändern. Weiterarbeit für Teil 2 auf `main`
   oder einem anderen Branch. Keine nachträgliche automatische Aktualisierung des Abgabe-Branches.

Beispiel bei bereits verbundenem Repository:

```bash
git add .
git commit -m "Projektarbeit Teil 1: Stromverbrauch 2024"
git switch -c abgabe-teil1
git push -u origin abgabe-teil1
```

Die Rohdatei ist im Paket enthalten. Es ist kein externer Rohdatenlink notwendig,
solange alle Dateien vollständig ins Repository übernommen werden.
Quellen und Rechte der Swissgrid-Daten bleiben bei der Quelle; dieses Projekt
beansprucht keine eigene Lizenz an den Rohdaten. Quellnachweis: `docs/QUELLEN.md`.

Vor der Einreichung müssen alle drei Gruppenmitglieder ihre Präsentationsteile
und den Rechenweg fachlich nachvollziehen. Eine individuelle Beitragsverteilung
wird nicht als bereits erbrachte Leistung erfunden. Siehe `docs/TEAM_LEITFADEN.md`.
