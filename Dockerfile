# Deployment-Umgebung fuer das Dashboard (Serving, Option A).
# Aufbau nach dem Kursbeispiel "Webbasiertes Deployment mit Docker & Flask"
# (Kursfolien Serving, PDF-S. 19-21). Unterschiede zum Beispiel: schlankes
# Python-Basisimage, Start ohne Root-Rechte, gunicorn statt Entwicklungsserver.
# Quelle Syntax: https://docs.docker.com/reference/dockerfile/
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=5000
WORKDIR /app

COPY requirements-teil2.txt .
RUN pip install --no-cache-dir -r requirements-teil2.txt

# Nur was die Anwendung braucht: gepruefte Datenbank aus Teil 1, Referenzdaten, Code.
COPY sql/ sql/
COPY data/processed/electricity.sqlite data/processed/electricity.sqlite
COPY data/reference/ data/reference/
COPY teil2/ teil2/

# Serving-Tabellen im Image neu aufbauen und pruefen. So passen Quelle und Serving sicher zusammen.
RUN python -m teil2.build_serving && python -m unittest discover -s teil2/tests -t .

# Eigener Benutzer ohne Schreibrecht auf Code und Datenbanken (Review B-03, dort geprueft).
RUN useradd --create-home dashboard
USER dashboard
EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:${PORT}/health')"
# exec: gunicorn wird Prozess 1 und erhaelt das Stoppsignal direkt (Review B-03: Stoppen 0,5 statt 10 s).
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT} --workers 2 'teil2.app:create_app()'"]
