"""M-150 : les archives rangées par sujet ; le contrôle de l'envoi sur GitHub."""

import re

from etude import archives as AR
from etude import envoi, plan, tout
from etude.chemins import SORTIES

ESSAIS = {"essai_m96.html", "essai_m98.html", "essai_m104.html", "essai_m108.html", "essai_m116.html", "essai_m119.html", "listes_m106.html"}


def test_les_sept_essais_sont_aux_archives_et_seulement_la():
    assert ESSAIS <= set(AR.FICHIERS)
    lecture = {f for e in plan.ETAGES if e["id"] != "archives" for f, *_ in e["pages"]}
    assert not (set(AR.FICHIERS) & lecture)
    assert not any("essai" in a[-1] or "listes_m106" in a[-1] for _, a in tout.ETAPES)


def test_chaque_archive_une_fois_rangee_par_date_et_presente():
    assert len(AR.FICHIERS) == len(set(AR.FICHIERS)) and all((SORTIES / f).exists() for f in AR.FICHIERS)
    for _, _, _, ps in AR.SUJETS:
        assert [p[2] for p in ps] == sorted(p[2] for p in ps)
        assert all(len(p) == 7 and all(p[:6]) for p in ps)


def test_la_page_mene_a_toutes_les_archives_et_aux_pages_d_aujourd_hui():
    h = AR.page_archives()
    assert all(f"href='{f}'" in h for f in AR.FICHIERS)
    lecture = {f for e in plan.ETAGES for f, *_ in e["pages"]} | {"etat.html"}
    assert {p[6] for p in AR.PAGES if p[6]} <= lecture
    assert "%ANCIENNES%" not in plan.NAV_JS and re.search(r'"essai_m96\.html"', plan.NAV_JS)


def test_envoi_recopie_les_reponses_sans_rien_retirer(tmp_path):
    s, c = tmp_path / "s", tmp_path / "c"
    (s / "tables").mkdir(parents=True)
    c.mkdir()
    (c / "validation_vieux_reponses.json").write_text("{}", encoding="utf-8")
    (s / "tables" / "validation_m1_reponses.json").write_text('{"a": "oui"}', encoding="utf-8")
    assert envoi.copier(s, c) == ["validation_m1_reponses.json"] and envoi.copier(s, c) == []
    assert (c / "validation_vieux_reponses.json").exists()


def test_envoi_dit_ce_qui_manque():
    assert envoi.bilan("", "abc", "abc") == []
    assert len(envoi.bilan(" M x.py\n?? y.py", "abc", "def")) == 2
