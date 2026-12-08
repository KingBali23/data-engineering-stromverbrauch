# Quellen Teil 2

Zitierweise nach dem Zitierleitfaden der SML (APA). Seitenangaben der Kursfolien sind PDF-Seiten des Moodle-Exports vom 1. Dezember 2026. Abrufdatum der Webquellen: 5. Dezember 2026, sofern nicht anders angegeben. Die Quellen von Teil 1 stehen in `docs/QUELLEN.md`.

## Daten

- Swissgrid AG. (2025). *Energieübersicht Schweiz 2024* [XLSX]. https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html. Tatsächlicher Stand: `data/raw/source_manifest.json` (SHA-256, Abruf 20.10.2026).
- Bundesamt für Energie BFE. (o. J.). *Energiedashboard Schweiz: Strom*. https://dashboard-energie.admin.ch/strom (abgerufen am 8. Dezember 2026, gespeicherte Fassung vom 28. November 2026). Verwendet für die Abgrenzung in Bericht 3.3.
- Swissgrid AG. (o. J.). *Energieübersicht Schweiz: Aggregierte Energiedaten aus dem Regelblock Schweiz*. https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html. Verwendet für: verfügbare Jahre 2009 bis 2026, monatliche Veröffentlichung, Korrekturen bis sechs Monate, Abgrenzung des Regelblocks.
- Bundesamt für Statistik. (2024, 22. August). *Bestand und Entwicklung der Bevölkerung der Schweiz im Jahr 2023: definitive Ergebnisse* [Medienmitteilung], Tabelle T2. https://dam-api.bfs.admin.ch/hub/api/dam/assets/32174452/master
- vacanza. (2026). *holidays* (Version 0.110) [Python-Paket]. https://github.com/vacanza/holidays. Feiertage der Schweiz je Kanton, Kategorie `public`.
- Kanton Aargau, Amt für Wirtschaft und Arbeit. (o. J.). *Merkblatt: Gesetzliche Feiertage im Kanton Aargau*. https://www.ag.ch/media/kanton-aargau/dvi/dokumente/awa/awa/arbeitnehmerschutz-im-betrieb/feiertage.pdf (abgerufen am 8. Dezember 2026). Beleg dafür, dass der 1. Mai im Aargau kein gesetzlicher Feiertag ist.

## Kursunterlagen und Vorgaben

- Reis, J. & Housley, M. (2022). *Fundamentals of Data Engineering*. O'Reilly Media.
- Rothstein, M. (2026, 15. September). *Data Engineering HS26: Organisatorisches* [Folien]. ZHAW Moodle. PDF-S. 4 (Leistungsnachweise), 6 (Projektarbeit Teil 2), 8 (Kriterien).
- Rothstein, M. (2026). *Architekturen* [Folien]. ZHAW Moodle. PDF-S. 35 (Trade-off-Profil, Compute-on-read und Materialisierung), 42 (Data Marts).
- Rothstein, M. (2026). *Ingestion* [Folien]. ZHAW Moodle. PDF-S. 22 (Snapshot und differentielle Extraktion).
- Rothstein, M. (2026). *Transformation* [Folien]. ZHAW Moodle. PDF-S. 4 (Lernziele, valide Extremfälle und Noise), 86 (Tukey-Boxplot, Median).
- Rothstein, M. (2026, 1. Dezember). *Serving* [Folien]. ZHAW Moodle. PDF-S. 3 (Lernziele), 8 (SLA und SLO), 9 (Anwendungsfall), 16–17 (Dashboards, Business Analytics), 19–21 (Deployment mit Docker und Flask).
- Rothstein, M. (2026, 24. November). *Projektarbeit: Feedback, Abgabetermine und Hinweise zum Kolloquium* [Ankündigung]. ZHAW Moodle. https://moodle.zhaw.ch/mod/forum/discuss.php?d=214828
- Rothstein, M. & Pechtor, V. (2026, 4. Dezember). *Gruppe 8: Feedback zu Eurer Projektarbeit* [E-Mail an die Gruppe].
- ZHAW. (2026). *Bewertungsraster für die Projektarbeiten* [XLSX], Blatt `LN2_Gruppe X`. ZHAW Moodle.
- ZHAW. (2026). *Semesterprogramm Data Engineering HS26* [PDF], S. 2. ZHAW Moodle. Kolloquium Teil 2 (2/2): Moodle-Abschnitt Woche 14.

## Methoden

- Fisher, R. A. (1935). *The design of experiments*. Oliver & Boyd. Ursprung des Randomisierungstests. Am Buch noch zu prüfen.
- Good, P. I. (2005). *Permutation, parametric and bootstrap tests of hypotheses* (3. Aufl.). Springer. Vorzeichen-Permutationstest für gepaarte Differenzen.
- Phipson, B. & Smyth, G. K. (2010). Permutation p-values should never be zero: Calculating exact p-values when permutations are randomly drawn. *Statistical Applications in Genetics and Molecular Biology, 9*(1), Artikel 39. https://doi.org/10.2202/1544-6115.1585
- Nielsen, J. (1993). *Usability engineering*. Academic Press. Kap. 5, Antwortzeiten (0,1 s, 1 s, 10 s). Kurzfassung: https://www.nngroup.com/articles/response-times-3-important-limits/

## Software und Dokumentation

- SQLite. (o. J.). *Appropriate uses for SQLite*. https://www.sqlite.org/whentouse.html
- GitHub. (o. J.). *About large files on GitHub*. https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github. Dateien über 100 MiB werden blockiert.
- Pallets. (2026). *Flask* (Version 3.1.3). https://flask.palletsprojects.com/
- Gunicorn. (2026). *Gunicorn* (Version 27.0.1). https://gunicorn.org/
- Plotly Technologies. (2026). *plotly.js* (Version 4.1.1, MIT-Lizenz), lokal eingebunden unter `teil2/web/static/plotly.min.js`. https://plotly.com/javascript/
- Docker Inc. (o. J.). *Dockerfile reference*. https://docs.docker.com/reference/dockerfile/
- Kursbeispiel `python_docker_example` (app.py, Dockerfile). ZHAW Moodle, Woche 12, Webbasiertes Deployment mit Docker und Flask. Vorlage für Aufbau von `teil2/app.py` und `Dockerfile`.
- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95. https://doi.org/10.1109/MCSE.2007.55. Abbildungen in `teil2/abbildungen.py`.

## KI-Hilfsmittel

- Anthropic. (2026). *Claude* [Large Language Model], Arbeitssitzung vom 5. Dezember 2026. Umfang: `KI_NUTZUNG.md`.
- OpenAI. (2026). *ChatGPT*, Arbeitssitzungen vom 20. Oktober und 29. November 2026 (Teil 1 und frühere Grundlage für Teil 2).

**Noch von der Gruppe zu prüfen:** Seitenzahlen der Kursfolien gegen die aktuelle Fassung auf Moodle, Nielsen (1993) am Buch, Versionen der Software auf dem eigenen Rechner.
