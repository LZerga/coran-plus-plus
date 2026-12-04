"""Plan des pages (M-51) : présentation seulement."""

from etude import pages, plan


def test_nav_contient_tous_les_etages_et_pages():
    n = plan.nav()
    for e in plan.ETAGES:
        assert f"data-e='{e['id']}'" in n
        for f, nom, _, _ in e["pages"]:
            assert f"href='{f}'" in n
    assert n.count("<nav") == 1 and n.count("</nav>") == 1
    assert pages.NAV == n


def test_refaire_nav_remplace_l_ancienne_et_la_nouvelle(tmp_path):
    ancienne = "<html><body><nav><a href='index.html'>Accueil</a><a href='x.html'>X</a></nav><h1>t</h1></body></html>"
    (tmp_path / "a.html").write_text(ancienne, encoding="utf-8")
    (tmp_path / "b.html").write_text("<html><body><nav class='nav'><style>x</style>vieux</nav><p>c</p></body></html>",
                                     encoding="utf-8")
    (tmp_path / "c.html").write_text("<html><body><p>sans nav</p></body></html>", encoding="utf-8")
    assert pages.refaire_nav(tmp_path) == 2
    for f in ("a.html", "b.html"):
        s = (tmp_path / f).read_text(encoding="utf-8")
        assert pages.NAV in s and s.count("<nav") == 1
    assert pages.refaire_nav(tmp_path) == 0            # rien ne change une seconde fois


def test_carte_et_archives(tmp_path):
    h = plan.page_carte({"date": "d", "code": "c"})     # journal incomplet : des tirets, pas d'erreur
    assert all(e["nom"] in h for e in plan.ETAGES) and "—" in h
    plan.ecrire(tmp_path)
    assert (tmp_path / "archives.html").exists() and not (tmp_path / "index.html").exists()


def test_page_etat(tmp_path):
    """M-70 : la page « état de l'étude » se fait sans tables, et lit les questions ouvertes d'A_TRANCHER."""
    from etude import etat
    a = tmp_path / "A_TRANCHER.md"
    a.write_text("| N° | Question | Défaut |\n|---|---|---|\n| M-1 (2) | **Une question.** Suite. | rien |\n", encoding="utf-8")
    assert etat.questions_ouvertes(a) == [("M-1 (2)", "Une question.")]
    h = etat.page_etat(tmp_path, a)
    assert "Une question." in h and "Table de la typologie absente" in h and "etat.html" in plan.nav()
    plan.ecrire(tmp_path)
    assert (tmp_path / "etat.html").exists()
