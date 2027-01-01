"""M-152 : ce qui est fixe dans un segment, une seule définition (« Le segment seul », « Les moules »).

- **Un mot fixe** : un mot sans racine qui n'est pas un nom propre (مِن, ٱلَّذِين, إِذَا, عَلَيهم). Les autres sont les **mots pleins** : ils varient.
- **Une lettre fixe** : une lettre collée avant un mot plein (بِـ, لِـ, كَـ, فَـ, سَـ, أَ, لَـ, يَٰـ, تَـ du serment). L'article n'en est pas : il fait partie du nom.
  مِن est fixe parce qu'il s'écrit seul ; بِـ l'est aussi, même collé. La واو est déjà un mot à part (D-02)."""

from __future__ import annotations

from . import pairs as P

TROU = "▢"
TATWIL = "\u0640"


def mot_fixe(a_racine: bool, nom_propre: bool) -> bool:
    return not (a_racine or nom_propre)


def drapeaux(els: list[P.El]) -> list[bool]:
    return [mot_fixe(e.kind == "root", e.kind == "name") for e in els]


def article(piece: str) -> bool:
    """ٱلْ, ٱل, ٱلَّ ; après لِ, l'article s'écrit sans son ٱ : لْ, ل (لِلْمُتَّقِين, لِلنَّاس)."""
    return piece[:1] in "ٱا" or piece in ("لْ", "ل")


def lettres(avant) -> str:
    """Les lettres fixes d'un mot plein, ensemble, dans l'ordre écrit : ["فَ", "بِ", "ٱلْ"] → فَبِ."""
    out = []
    for x in avant:
        if article(x):
            break
        out.append(x)
    return "".join(out)


def reste(forme: str, colle: str) -> str:
    """Le mot plein sans ses lettres fixes ; le mot entier si l'écriture les a fondues."""
    return forme[len(colle):] if colle and forme.startswith(colle) else forme


def ecrire(colle: str) -> str:
    """بِ → بِـ : la lettre attend son mot. Après une lettre qui ne s'attache pas (أَ), rien à ajouter."""
    return colle + ("" if colle.rstrip("\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652\u0670")[-1:] in "أءاٱو" else TATWIL)
