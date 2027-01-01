"""Step 8: the web interface, in Arabic, over the same functions as the command line.

    python -m quran_harness web        # then open http://127.0.0.1:8000

The server only reads the database. It renders the same Markdown as the command
line (`identite`, `fiche`, `paire`) and turns it into HTML: the page shows exactly
what the command prints. Every answer carries the reading and the code version.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from fastapi import Body, FastAPI, HTTPException
from fastapi.responses import FileResponse

from .. import __version__, comparison, pairs, reading_checks, root_cases, root_identity, sheet
from ..config import default_pause, load_config, pause_choices, with_pause
from ..families import forms_for
from ..labels import t
from ..sources import PROJECT_ROOT
from ..segmentation import selected_scheme
from ..units import FormSettings, forms_of_root
from .markdown import to_html

PAGE = Path(__file__).parent / "index.html"
PAUSE_LABELS = {"strict": "waqf-strict", "souple": "waqf-souple", "verset": "aya"}


def _case_summaries(connection: sqlite3.Connection, root: str | None = None, form: str | None = None) -> list[dict]:
    """Cases of divergent roots that a root or a form touches (Q46), as the page shows them."""
    found = root_cases.cases_for_root(connection, root) if root else root_cases.cases_for_form(connection, form)
    arbitrations = root_cases.load_arbitrations()
    summaries = []
    for case in found:
        entry = arbitrations.get(case.key)
        summaries.append({
            "id": case.id,
            "label": case.label,
            "origin": case.qac_roots or root_cases.NO_ROOT,
            "corrected": case.alt_roots or root_cases.NO_ROOT,
            "words": len(case.word_ids),
            "forms": [f for f, _ in case.forms[:3]],
            "choice": entry["choix"] if entry else None,
            "author": entry["auteur"] if entry else None,
            "date": entry["date"] if entry else None,
        })
    return summaries


def _with_grid(page: str, found) -> str:
    """The grid of all the pairs of the form, set before the analysis part of the sheet."""
    from .. import visuals

    grid = visuals.relation_grid(found.analysis, found.form)
    marker = "<h3>ج."
    return page.replace(marker, grid + marker, 1) if grid and marker in page else page + grid


def create_app(db_path: Path, studies_path: Path | None = None) -> FastAPI:
    app = FastAPI(title="Coran++", version=__version__)
    studies = (studies_path or PROJECT_ROOT / "sorties").resolve()

    def connect() -> tuple[sqlite3.Connection, dict[str, str]]:
        if not db_path.is_file():
            raise HTTPException(503, t("no_database"))
        connection = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True)
        return connection, dict(connection.execute("SELECT key, value FROM meta"))

    def configured(pause: str | None) -> dict:
        try:
            return with_pause(load_config(), pause)
        except ValueError as error:
            raise HTTPException(400, str(error)) from None

    def required(text: str) -> str:
        text = text.strip()
        if not text:
            raise HTTPException(400, t("empty_query"))
        return text

    @app.get("/", include_in_schema=False)
    def page() -> FileResponse:
        # No cache: after an update, the browser takes the new page at once.
        return FileResponse(PAGE, media_type="text/html; charset=utf-8", headers={"Cache-Control": "no-cache"})

    @app.get("/api/meta")
    def meta() -> dict:
        config = load_config()
        return {
            "version": __version__,
            "pauses": [{"id": p, "label": t(PAUSE_LABELS.get(p, p))} for p in pause_choices(config)],
            "default_pause": default_pause(config),
        }

    @app.get("/api/racine")
    def racine(q: str) -> dict:
        """Home page of a root: its identity (level 0) and the forms one can open."""
        root = required(q)
        connection, meta = connect()
        try:
            found = root_identity.identity(connection, root)
            if found is None:
                raise HTTPException(404, t("no_root"))
            forms = [{"form": f.form, "occurrences": f.occurrences, "ayas": f.ayas} for f in forms_of_root(connection, root)]
            return {"root": found.root, "html": to_html(root_identity.render(found, meta)), "forms": forms,
                    "cases": _case_summaries(connection, root=found.root)}
        finally:
            connection.close()

    @app.get("/api/fiche")
    def fiche(q: str, pause: str | None = None, detail: bool = False, stats: bool = False) -> dict:
        """The sheet of a form. Typed without vowels, the most frequent form is shown and the others listed."""
        typed = required(q)
        config = configured(pause)
        connection, meta = connect()
        try:
            candidates = forms_for(connection, typed, FormSettings.from_config(config))
            if not candidates:
                raise HTTPException(404, t("no_occurrence"))
            form = next(iter(candidates))
            found = sheet.build(connection, form, selected_scheme(config), config, with_stats=stats)
            return {
                "form": form,
                "candidates": [{"form": f, "occurrences": n} for f, n in candidates.items()],
                "html": _with_grid(to_html(sheet.render(found, meta, config, detail=detail)), found),
                "cases": _case_summaries(connection, form=form),
                "variants": reading_checks.summaries(connection, set(found.words)),
            }
        finally:
            connection.close()

    @app.get("/api/cas")
    def cas(id: str, racine: str | None = None) -> dict:
        """A case of divergent roots in full: what each choice gives, the witnesses of لسان العرب."""
        connection, meta = connect()
        try:
            case = root_cases.find(connection, id)
            if case is None:
                raise HTTPException(404, f"{t('rc_title')} : {id} ?")
            summary = next(s for s in _case_summaries(connection, form=case.forms[0][0]) if s["id"] == case.id) if case.forms else {}
            return {"case": summary, "html": to_html(root_cases.render(connection, case, meta, racine or None, commands=False))}
        finally:
            connection.close()

    @app.post("/api/arbitrage")
    def arbitrage(body: dict = Body(...)) -> dict:
        """The author decides a case: written to data/arbitrages_racines.yaml, then applied to the database."""
        if not db_path.is_file():
            raise HTTPException(503, t("no_database"))
        connection = sqlite3.connect(db_path)  # the only place where the page writes
        try:
            case = root_cases.find(connection, str(body.get("cas", "")))
            if case is None:
                raise HTTPException(404, f"{t('rc_title')} : {body.get('cas')} ?")
            try:
                entry = root_cases.save_arbitration(case, str(body.get("choix", "")), str(body.get("auteur", "")),
                                                    str(body.get("justification", "")), str(body.get("reference", "")))
            except ValueError as error:
                raise HTTPException(400, str(error)) from None
            report = root_cases.apply(connection, load_config()["roots"]["default"])
            return {"entry": entry, "report": report}
        finally:
            connection.close()

    @app.post("/api/classement")
    def classement(body: dict = Body(...)) -> dict:
        """The author classes a type of difference between riwayat: written to data/classement_variantes.yaml (Q47)."""
        connection, _ = connect()
        try:
            variant = reading_checks.find(connection, str(body.get("type", "")))
            if variant is None:
                raise HTTPException(404, f"{t('rv_type')} : {body.get('type')} ?")
            try:
                entry = reading_checks.save_class(variant, str(body.get("classe", "")), str(body.get("auteur", "")),
                                                  str(body.get("justification", "")), str(body.get("reference", "")))
            except ValueError as error:
                raise HTTPException(400, str(error)) from None
            return {"entry": entry}
        finally:
            connection.close()

    @app.get("/api/comparer")
    def comparer(a: str, b: str, pause: str | None = None, detail: bool = False, stats: bool = False) -> dict:
        """Two forms of the same root compared (level 5). Typed without vowels: the most frequent form of each."""
        config = configured(pause)
        connection, meta = connect()
        try:
            chosen, notes = [], []
            for typed in (required(a), required(b)):
                candidates = forms_for(connection, typed, FormSettings.from_config(config))
                if not candidates:
                    raise HTTPException(404, f"{t('no_occurrence')} ({typed})")
                form = next(iter(candidates))
                if len(candidates) > 1:
                    others = "، ".join(f"{f} ({n})" for f, n in list(candidates.items())[1:])
                    notes.append(t("retained", typed=typed, form=form, n=candidates[form], others=others))
                chosen.append(form)
            try:
                found = comparison.compare_forms(connection, *chosen, selected_scheme(config), config, with_stats=stats)
            except ValueError:
                raise HTTPException(400, t("not_same_root")) from None
            return {"forms": chosen, "notes": notes, "html": to_html(comparison.render(found, meta, detail=detail))}
        finally:
            connection.close()

    @app.get("/api/etudes")
    def etudes() -> dict:
        """The studies already run (command `etude`), most recent first."""
        found = []
        if studies.is_dir():
            for report in studies.glob("*/*/00_التقرير.md"):
                folder = report.parent
                found.append({"root": folder.parent.name, "name": folder.name,
                              "path": folder.relative_to(studies).as_posix(), "time": report.stat().st_mtime})  # fmt: skip
        found.sort(key=lambda s: -s["time"])
        return {"studies": found}

    @app.get("/api/etude")
    def etude(chemin: str) -> dict:
        """One file of a study (report, sheet, comparison), as HTML. Only files inside the studies folder."""
        target = (studies / chemin).resolve()
        if studies not in target.parents or target.suffix != ".md" or not target.is_file():
            raise HTTPException(404, t("no_study"))
        path = target.relative_to(studies).as_posix()
        root, cases = path.split("/")[0], []
        if db_path.is_file():  # cases of divergent roots that the root of this study touches (Q46)
            connection, _ = connect()
            try:
                cases = _case_summaries(connection, root=root)
            finally:
                connection.close()
        return {"path": path, "root": root, "cases": cases, "html": to_html(target.read_text(encoding="utf-8"))}

    @app.get("/api/paire")
    def paire(a: str, b: str, pivot: str) -> dict:
        """Two passages compared directly around a reference form (level 1)."""
        connection, meta = connect()
        try:
            try:
                first, second = (pairs.cells_of_span(connection, *pairs.parse_span(required(x))) for x in (a, b))
            except ValueError as error:
                raise HTTPException(400, str(error)) from None
            indexes = []
            for cells in (first, second):
                index = pairs.pivot_index(cells, required(pivot))
                if index is None:
                    raise HTTPException(404, t("not_in_span", form=pivot, text=" ".join(c.text for c in cells)))
                indexes.append(index)
            signature = pairs.compare(first, indexes[0], second, indexes[1], pairs.PairSettings.from_config(load_config()))
            from .. import visuals

            drawing = (f"<h2>الرسم</h2><div class='scroll'>{visuals.pair_svg(first, indexes[0], second, indexes[1], signature)}</div>"
                       f"{visuals.LEGEND}<h3>الخلاصة</h3>{''.join(visuals.pair_summary(first, indexes[0], second, indexes[1], signature))}")
            return {"html": drawing + to_html(pairs.render_pair(first, second, signature, a, b, pivot, meta))}
        finally:
            connection.close()

    return app
