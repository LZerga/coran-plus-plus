# Coran++ v2 — reconstruction (2026-10-27)

Reconstruction complète, à côté de l'ancien code (`src/quran_harness/`, toujours utilisé par
l'interface web). Le cadre de travail est dans [PROMPT.md](PROMPT.md) ; les décisions sont
dans [../QUESTIONS.md](../QUESTIONS.md) (section « Reconstruction v2 ») ; les résultats dans
`sorties/rapport.html`.

| Module | Rôle |
|---|---|
| `coranpp2/text.py` | niveaux du texte, forme, base (règles D-02, D-04, Q21, Q27, Q42) |
| `coranpp2/corpus.py` | corpus relu depuis les fichiers bruts : cases, racines, segments |
| `coranpp2/pairs.py` | niveau 1 : comparaison de deux segments (codes E, opérations O, types R) |
| `coranpp2/families.py` | niveau 2 : familles, seuil de lien tiré du hasard, regroupement en moyenne |
| `coranpp2/matrix.py` | niveau 3 : matrices, cinq comportements de colonnes, contraintes |
| `coranpp2/variations.py` | transformations : variations minimales dans tout le Coran, paradigmes |
| `coranpp2/roots.py` | corrélations : champs d'association, attirance orientée (ΔP) |
| `coranpp2/morphctx.py` | transformation de la forme ↔ transformation du contexte |
| `coranpp2/polarity.py` | négation (grammaire citée, couche d'analyse) |
| `coranpp2/huruf.py` | typologie des حروف : données contre typologie reçue |
| `coranpp2/close_roots.py` | racines proches (قلب / فؤاد / صدر) |
| `coranpp2/tradition.py` | confrontation avec الإسكافي، الكرماني، ابن الزبير (OpenITI) : passages rapprochés, rappel, écarts |
| `coranpp2/windows.py` | variations minimales à fenêtre libre (alignement local des versets), deux régimes |
| `coranpp2/recits.py` | récits parallèles (blocs de versets) et rime de la clôture |
| `coranpp2/ordre.py` | lois d'ordre (« X و Y », hiérarchie) et exclusions |
| `coranpp2/foncteur.py` | la transformation comme opérateur ; part propre à la racine |
| `coranpp2/cloture.py` | ce qui décide le dernier mot d'un verset |
| `coranpp2/identite.py` | identité formelle et identité narrative ; lettres |
| `coranpp2/pause.py` | la pause comme frontière, force des signes |
| `coranpp2/choix.py` | obligations et interdits de formes de chaque racine |
| `coranpp2/report.py`, `svg.py` | rapport HTML et figures |

```bash
.venv/Scripts/python.exe v2/run_all.py
.venv/Scripts/python.exe v2/run_tradition.py   # la confrontation seule, puis v2/rebuild_report.py
.venv/Scripts/python.exe v2/run_windows.py      # les fenêtres libres seules (après run_tradition)
.venv/Scripts/python.exe v2/run_recits.py       # récits et rime (après run_windows)
.venv/Scripts/python.exe v2/run_explorations.py # ordre, opérateurs, clôture, identité
.venv/Scripts/python.exe -m pytest v2/tests -q
```
