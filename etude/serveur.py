"""Petit serveur local pour les pages de `sorties/` (JOURNAL M-47).

    ../.venv/Scripts/python.exe etude/serveur.py [PORT]

Il sert les fichiers de `sorties/` comme `http.server`, et il reçoit en plus les réponses des pages de
validation à l'aveugle : chaque changement de réponse est envoyé ici et écrit tout de suite dans
`sorties/tables/<nom>_reponses.csv` (et `.json`). Les réponses ne dépendent donc plus de la mémoire du navigateur.
Écoute seulement sur 127.0.0.1.
"""

from __future__ import annotations

import csv
import io
import json
import re
import socket
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SORTIES = Path(__file__).resolve().parent.parent / "sorties"
TABLES = SORTIES / "tables"
NOM = re.compile(r"^/reponses/(validation[a-z0-9_]*)$")


def vers_csv(n: int, etat: dict) -> str:
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["num", "reponse", "commentaire"])
    for i in range(1, n + 1):
        r = etat.get(str(i)) or {}
        w.writerow([i, r.get("v", ""), r.get("c", "")])
    return out.getvalue()


class Gestion(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")   # toujours la dernière version des pages
        super().end_headers()

    def _nom(self) -> str | None:
        m = NOM.match(self.path.split("?")[0])
        return m.group(1) if m else None

    def do_GET(self):
        nom = self._nom()
        if nom is None:
            return super().do_GET()
        f = TABLES / f"{nom}_reponses.json"
        corps = f.read_bytes() if f.exists() else b"{}"
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    def do_POST(self):
        nom = self._nom()
        if nom is None:
            self.send_error(404)
            return
        try:
            donnees = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode("utf-8"))
            n, etat = int(donnees["n"]), dict(donnees["etat"])
        except (ValueError, KeyError, TypeError):
            self.send_error(400)
            return
        TABLES.mkdir(parents=True, exist_ok=True)
        (TABLES / f"{nom}_reponses.json").write_text(json.dumps(etat, ensure_ascii=False, indent=0), encoding="utf-8")
        (TABLES / f"{nom}_reponses.csv").write_text("﻿" + vers_csv(n, etat), encoding="utf-8")
        self.send_response(204)
        self.end_headers()


class Serveur(ThreadingHTTPServer):
    """Un seul serveur par port : sous Windows, la réutilisation d'adresse laisserait deux serveurs écouter ensemble."""
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def main(port: int = 8765) -> None:
    try:
        serveur = Serveur(("127.0.0.1", port), partial(Gestion, directory=str(SORTIES)))
    except OSError:
        print(f"Le serveur des pages tourne déjà sur http://127.0.0.1:{port}/ : rien à faire, vous pouvez fermer cette fenêtre.")
        return
    print(f"sert {SORTIES} sur http://127.0.0.1:{port}/", flush=True)
    serveur.serve_forever()


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8765)
