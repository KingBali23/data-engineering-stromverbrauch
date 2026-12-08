"""Web-Anwendung fuer die Phase Serving, Option A (Analytik).

Flask liefert die Oberflaeche (teil2/web) und eine kleine JSON-Schnittstelle.
Jeder Endpunkt entspricht einer typischen Abfrage aus teil2/queries.py. Die
Datenbanken werden nur lesend geoeffnet. Aufbau nach dem Kursbeispiel
"Webbasiertes Deployment mit Docker & Flask" (Kursfolien Serving, 1.12.2026,
PDF-S. 19-21), statt eines Modells wird hier die Serving-Datenbank bereitgestellt.
Flask-Dokumentation: https://flask.palletsprojects.com/ (Application Factories).

Start lokal:   python -m teil2.app            -> http://localhost:5000
Start Docker:  siehe README.md
KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
from __future__ import annotations

import os
from pathlib import Path
import sqlite3
import time

from flask import Flask, jsonify, request, send_from_directory

from teil2 import config, queries
from teil2.build_serving import check_current

WEB = Path(__file__).resolve().parent / "web"


def create_app(serving_db: Path = config.SERVING_DB, core_db: Path = config.CORE_DB) -> Flask:
    app = Flask(__name__, static_folder=str(WEB / "static"), static_url_path="/static")
    app.json.ensure_ascii = False
    # Vertragspruefung einmal beim Start: passt die Serving-Datenbank zur Quelle?
    try:
        check_current(core_db, serving_db)
        contract = {"ok": True, "message": "Serving-Datenbank passt zu Vertragsversion, Quelldatenbank, Referenztabellen und Festlegungen."}
    except (ValueError, FileNotFoundError, sqlite3.Error) as problem:   # leere oder defekte Datei: Review B-05
        contract = {"ok": False, "message": str(problem)}

    def answer(function, *args, **kwargs):
        """Abfrage ausfuehren und die Serverzeit mitgeben (sichtbar im Dashboard)."""
        tick = time.perf_counter_ns()
        data = function(*args, **kwargs)
        return jsonify({"data": data, "meta": {"query_ms": round((time.perf_counter_ns() - tick) / 1e6, 2)}})

    def period(prefix: str = "") -> tuple[str, str]:
        return request.args.get(prefix + "start", ""), request.args.get(prefix + "end", "")

    @app.errorhandler(ValueError)
    def invalid_input(problem):
        return jsonify({"error": str(problem)}), 400

    @app.errorhandler(FileNotFoundError)
    def missing_database(problem):
        return jsonify({"error": f"{problem}. Zuerst python -m teil2.build_serving ausführen."}), 503

    @app.get("/")
    def index():
        return send_from_directory(WEB, "index.html")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok" if contract["ok"] else "veraltet", **contract}), 200 if contract["ok"] else 503

    @app.get("/api/status")
    def status():
        return answer(lambda: {"contract": contract, "metadata": queries.metadata(serving_db),
                               "defaults": {"threshold_pct": config.FLAG_THRESHOLD_PCT, "slo_ms": config.SLO_MS,
                                            "day_types": list(config.DAY_TYPES)}})

    @app.get("/api/daily")
    def daily():
        return answer(queries.daily, *period(), request.args.get("day_type", "Alle"), serving_db)

    @app.get("/api/summary")
    def summary():
        return answer(queries.summary, *period(), request.args.get("day_type", "Alle"), serving_db)

    @app.get("/api/compare")
    def compare():
        return answer(queries.compare, *period("a_"), *period("b_"), request.args.get("day_type", "Alle"), serving_db)

    @app.get("/api/profile")
    def profile():
        return answer(queries.hourly_profile, *period(), serving_db)

    @app.get("/api/windows")
    def flagged_windows():
        try:
            threshold = float(request.args.get("threshold", config.FLAG_THRESHOLD_PCT))
        except ValueError:
            raise ValueError("Die Schwelle muss eine Zahl sein.") from None
        if not 1 <= threshold <= 50:
            raise ValueError("Die Schwelle muss zwischen 1 und 50 Prozent liegen.")
        return answer(queries.flagged_windows, *period(), threshold, serving_db)

    @app.get("/api/day")
    def day():
        return answer(queries.day_detail, request.args.get("date", ""), core_db, serving_db)

    @app.get("/api/monthly")
    def monthly():
        return answer(queries.monthly, *period(), serving_db)

    @app.after_request
    def headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        if request.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    return app


if __name__ == "__main__":
    # Lokaler Start. Im Container uebernimmt gunicorn (siehe Dockerfile).
    create_app().run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", 5000)), debug=False)
