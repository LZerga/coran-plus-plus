"""Serveur des pages : les réponses de validation sont écrites dans le projet (M-47)."""

import json
import threading
import urllib.request
from functools import partial
from http.server import ThreadingHTTPServer

from etude import serveur as S


def test_vers_csv():
    t = S.vers_csv(3, {"1": {"v": "oui"}, "3": {"v": "non", "c": "a, \"b\""}})
    assert t.splitlines() == ["num,reponse,commentaire", "1,oui,", "2,,", '3,non,"a, ""b"""']


def test_aller_retour(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "TABLES", tmp_path)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(S.Gestion, directory=str(tmp_path)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/reponses/validation_essai"
    try:
        assert json.loads(urllib.request.urlopen(base).read()) == {}
        corps = json.dumps({"n": 2, "etat": {"2": {"v": "oui", "c": "ok"}}}).encode()
        assert urllib.request.urlopen(urllib.request.Request(base, data=corps, method="POST")).status == 204
        assert json.loads(urllib.request.urlopen(base).read()) == {"2": {"v": "oui", "c": "ok"}}
        assert (tmp_path / "validation_essai_reponses.csv").read_text(encoding="utf-8-sig").splitlines()[2] == "2,oui,ok"
    finally:
        srv.shutdown()
