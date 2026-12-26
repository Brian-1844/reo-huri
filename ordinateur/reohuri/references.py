"""Références bibliques : « John three sixteen », « John 3.16 », « Mark 1045 »
deviennent « John 3:16 », « Mark 10:45 ».

Travaille sur la liste de mots minutés, avant la ponctuation : les mots d'une
référence sont « verrouillés » pour que le modèle de ponctuation n'y coupe pas
de phrase. Aucune dépendance : ce module est testé seul, et son double Kotlin
(References.kt) doit donner exactement le même résultat.
"""
from __future__ import annotations

import re

from .texte import Mot

# Nom canonique, noms entendus (en minuscules), nombre de chapitres, préfixe numéroté possible
_LIVRES = [
    ("Genesis", ["genesis"], 50), ("Exodus", ["exodus"], 40), ("Leviticus", ["leviticus"], 27),
    ("Numbers", ["numbers"], 36), ("Deuteronomy", ["deuteronomy"], 34), ("Joshua", ["joshua"], 24),
    ("Judges", ["judges"], 21), ("Ruth", ["ruth"], 4), ("Samuel", ["samuel"], 31),
    ("Kings", ["kings"], 25), ("Chronicles", ["chronicles"], 36), ("Ezra", ["ezra"], 10),
    ("Nehemiah", ["nehemiah"], 13), ("Esther", ["esther"], 10), ("Job", ["job"], 42),
    ("Psalm", ["psalm", "psalms"], 150), ("Proverbs", ["proverbs"], 31),
    ("Ecclesiastes", ["ecclesiastes"], 12),
    ("Song of Solomon", ["song of solomon", "song of songs"], 8), ("Isaiah", ["isaiah"], 66),
    ("Jeremiah", ["jeremiah"], 52), ("Lamentations", ["lamentations"], 5), ("Ezekiel", ["ezekiel"], 48),
    ("Daniel", ["daniel"], 12), ("Hosea", ["hosea"], 14), ("Joel", ["joel"], 3), ("Amos", ["amos"], 9),
    ("Obadiah", ["obadiah"], 1), ("Jonah", ["jonah"], 4), ("Micah", ["micah"], 7), ("Nahum", ["nahum"], 3),
    ("Habakkuk", ["habakkuk"], 3), ("Zephaniah", ["zephaniah"], 3), ("Haggai", ["haggai"], 2),
    ("Zechariah", ["zechariah"], 14), ("Malachi", ["malachi"], 4), ("Matthew", ["matthew"], 28),
    ("Mark", ["mark"], 16), ("Luke", ["luke"], 24), ("John", ["john"], 21), ("Acts", ["acts"], 28),
    ("Romans", ["romans"], 16), ("Corinthians", ["corinthians"], 16), ("Galatians", ["galatians"], 6),
    ("Ephesians", ["ephesians"], 6), ("Philippians", ["philippians"], 4), ("Colossians", ["colossians"], 4),
    ("Thessalonians", ["thessalonians"], 5), ("Timothy", ["timothy"], 6), ("Titus", ["titus"], 3),
    ("Philemon", ["philemon"], 1), ("Hebrews", ["hebrews"], 13), ("James", ["james"], 5),
    ("Peter", ["peter"], 5), ("Jude", ["jude"], 1), ("Revelation", ["revelation", "revelations"], 22),
]
# Livres qui existent en plusieurs parties : 1 Samuel, 2 Kings, 3 John…
_NUMEROTES = {"Samuel": 2, "Kings": 2, "Chronicles": 2, "Corinthians": 2, "Thessalonians": 2,
              "Timothy": 2, "Peter": 2, "John": 3}
# Chapitres maximum quand le livre est précédé d'un numéro (1 John, 2 Peter…)
_CHAPITRES_NUMEROTES = {"John": 5, "Peter": 5, "Samuel": 31, "Kings": 22, "Chronicles": 36,
                        "Corinthians": 16, "Thessalonians": 5, "Timothy": 6}
# Noms qui sont aussi des prénoms ou des mots courants : « John three » seul n'est pas converti
_AMBIGUS = {"Numbers", "Judges", "Ruth", "Job", "Daniel", "Joel", "Amos", "Jonah", "Micah", "Matthew",
            "Mark", "Luke", "John", "Acts", "Titus", "James", "Peter", "Jude", "Samuel", "Kings",
            "Timothy", "Esther", "Ezra", "Hosea", "Joshua", "Philemon"}

_PREFIXES = {"first": 1, "1st": 1, "1": 1, "second": 2, "2nd": 2, "2": 2, "ii": 2,
             "third": 3, "3rd": 3, "3": 3, "iii": 3}

_UNITES = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
           "eight": 8, "nine": 9}
_DIZ_SPECIALES = {"ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
                  "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19}
_DIZAINES = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
             "eighty": 80, "ninety": 90}

_CHIFFRES = re.compile(r"^(\d{1,4})(?:[:.](\d{1,3}))?(?:[-–](\d{1,3}))?$")
_BORD_G = re.compile(r"^[^\w]+")
_BORD_D = re.compile(r"[^\w]+$")
_FIN = re.compile(r"[.?!…]$")
_VERSET_MAX = 176


def _cle(texte: str) -> str:
    """Mot en minuscules sans ponctuation autour ; garde « 3:16 », « 4-7 »."""
    t = texte.lower()
    t = _BORD_G.sub("", t)
    t = _BORD_D.sub("", t)
    return t


def _livre(cles: list[str], i: int):
    """Livre qui commence à i : (index dans _LIVRES, nombre de mots lus) ou None."""
    meilleur = None
    for k, (_nom, entendus, _ch) in enumerate(_LIVRES):
        for e in entendus:
            parties = e.split(" ")
            if cles[i:i + len(parties)] == parties and (meilleur is None or len(parties) > meilleur[1]):
                meilleur = (k, len(parties))
    return meilleur


def _sous_cent(cles: list[str], i: int):
    """Nombre de 0 à 99 écrit en lettres à partir de i : (valeur, mots lus) ou None."""
    if i >= len(cles):
        return None
    w = cles[i]
    if "-" in w:                                     # « thirty-eight »
        a, _, b = w.partition("-")
        if a in _DIZAINES and b in _UNITES and _UNITES[b] > 0:
            return _DIZAINES[a] + _UNITES[b], 1
        return None
    if w in _DIZ_SPECIALES:
        return _DIZ_SPECIALES[w], 1
    if w in _DIZAINES:
        if i + 1 < len(cles) and cles[i + 1] in _UNITES and _UNITES[cles[i + 1]] > 0:
            return _DIZAINES[w] + _UNITES[cles[i + 1]], 2
        return _DIZAINES[w], 1
    if w in _UNITES:
        return _UNITES[w], 1
    return None


def _nombre_lettres(cles: list[str], i: int):
    """Nombre de 0 à 999 écrit en lettres : (valeur, mots lus) ou None."""
    if i >= len(cles):
        return None
    if i + 1 < len(cles) and cles[i + 1] == "hundred" and (cles[i] == "a" or cles[i] in _UNITES):
        centaines = 1 if cles[i] == "a" else _UNITES[cles[i]]
        if centaines == 0:
            return None
        j = i + 2
        if j < len(cles) and cles[j] == "and":
            reste = _sous_cent(cles, j + 1)
            if reste:
                return centaines * 100 + reste[0], 3 + reste[1]
            return centaines * 100, 2
        reste = _sous_cent(cles, j)
        if reste:
            return centaines * 100 + reste[0], 2 + reste[1]
        return centaines * 100, 2
    return _sous_cent(cles, i)


def _nombre(cles: list[str], i: int):
    """(valeur, verset, fin_de_plage, mots lus, en_chiffres) ou None."""
    if i >= len(cles):
        return None
    m = _CHIFFRES.match(cles[i])
    if m:
        return (int(m.group(1)), int(m.group(2)) if m.group(2) else None,
                int(m.group(3)) if m.group(3) else None, 1, True)
    r = _nombre_lettres(cles, i)
    if r:
        return r[0], None, None, r[1], False
    return None


def _decouper(n: int, chapitres: int):
    """« 1045 » après Mark -> (10, 45) : seul découpage valide, sinon None."""
    s = str(n)
    possibles = []
    for k in range(1, len(s)):
        a, b = s[:k], s[k:]
        if b.startswith("0"):
            continue
        if 1 <= int(a) <= chapitres and 1 <= int(b) <= _VERSET_MAX:
            possibles.append((int(a), int(b)))
    return possibles[0] if len(possibles) == 1 else None


def _lire_reference(cles: list[str], i: int):
    """Essaie de lire une référence à partir de i. Renvoie (texte, mots lus) ou None."""
    j = i
    prefixe = None
    if cles[j] in _PREFIXES and j + 1 < len(cles):
        prefixe = _PREFIXES[cles[j]]
        j += 1
    livre = _livre(cles, j)
    if livre is None:
        return None
    k, n_livre = livre
    nom, _e, chapitres = _LIVRES[k]
    if prefixe is not None:
        if nom not in _NUMEROTES or prefixe > _NUMEROTES[nom]:
            return None
        chapitres = _CHAPITRES_NUMEROTES.get(nom, chapitres)
    elif nom in ("Corinthians", "Thessalonians", "Chronicles", "Kings"):
        return None                                  # « Corinthians » sans numéro : on ne devine pas
    titre = (f"{prefixe} " if prefixe else "") + nom
    j += n_livre

    mot_chapitre = False
    if j < len(cles) and cles[j] in ("chapter", "chapters"):
        mot_chapitre = True
        j += 1
    a = _nombre(cles, j)
    if a is None:
        return None
    chap, verset, fin, lus, chiffres = a
    j += lus

    if verset is None and fin is None:
        if j < len(cles) and cles[j] in ("verse", "verses"):
            b = _nombre(cles, j + 1)
            if b is None or b[1] is not None:
                return None
            verset, fin = b[0], b[2]
            j += 1 + b[3]
        elif not mot_chapitre:
            b = _nombre(cles, j)
            if b is not None and b[1] is None and (b[4] == chiffres):
                verset, fin = b[0], b[2]
                j += b[3]
        if verset is not None and fin is None and j + 1 < len(cles) and cles[j] in ("through", "thru", "to"):
            c = _nombre(cles, j + 1)
            if c is not None and c[1] is None and c[2] is None:
                fin = c[0]
                j += 1 + c[3]
    elif verset is None and fin is not None:
        return None                                  # « 4-7 » juste après le livre : on ne devine pas

    if verset is None:
        if chap > chapitres and chiffres and not mot_chapitre:
            d = _decouper(chap, chapitres)           # « Mark 1045 » -> Mark 10:45
            if d is None:
                return None
            chap, verset = d
        elif not 1 <= chap <= chapitres:
            return None
        elif mot_chapitre:
            return f"{titre} chapter {chap}", j - i
        elif chiffres or (nom in _AMBIGUS and prefixe is None):
            return None                              # déjà en chiffres, ou « John three » (prénom ?)
        else:
            return f"{titre} {chap}", j - i
    if not 1 <= chap <= chapitres or not 1 <= verset <= _VERSET_MAX:
        return None
    if fin is not None and not verset < fin <= _VERSET_MAX:
        return None
    texte = f"{titre} {chap}:{verset}" + (f"-{fin}" if fin is not None else "")
    return texte, j - i


def _lire_verset(cles: list[str], i: int):
    """« verse thirty eight » -> « verse 38 », « verses four through seven » -> « verses 4-7 »."""
    mot = cles[i]
    a = _nombre(cles, i + 1)
    if a is None or a[4] or a[1] is not None:
        return None
    valeur, lus = a[0], 1 + a[3]
    if not 1 <= valeur <= _VERSET_MAX:
        return None
    if mot in ("verse", "verses") and i + lus + 1 < len(cles) and cles[i + lus] in ("through", "thru", "to"):
        c = _nombre(cles, i + lus + 1)
        if c is not None and not c[4] and valeur < c[0] <= _VERSET_MAX:
            return f"{mot} {valeur}-{c[0]}", lus + 1 + c[3]
    return f"{mot} {valeur}", lus


def convertir(mots: list[Mot]) -> list[Mot]:
    """Remplace les références trouvées ; les mots d'une référence sont verrouillés."""
    cles = [_cle(m.texte) for m in mots]
    sortie: list[Mot] = []
    i = 0
    while i < len(mots):
        r = None
        if cles[i]:
            r = _lire_reference(cles, i)
            if r is None and cles[i] in ("verse", "verses", "chapter", "chapters"):
                r = _lire_verset(cles, i)
        if r is not None:
            texte, lus = r
            # Une fin de phrase au milieu (« … to Mark. Ten people … ») : ce n'est pas une référence
            if any(_FIN.search(mots[i + k].texte) and not _CHIFFRES.match(cles[i + k])
                   for k in range(lus - 1)):
                r = None
        if r is None:
            sortie.append(mots[i])
            i += 1
            continue
        texte, lus = r
        debut = _BORD_G.match(mots[i].texte)
        fin = _BORD_D.search(mots[i + lus - 1].texte)
        parties = texte.split(" ")
        if debut:
            parties[0] = debut.group(0) + parties[0]
        if fin:
            parties[-1] += fin.group(0)
        t0, t1 = mots[i].t, mots[i + lus - 1].fin
        for n, p in enumerate(parties):
            sortie.append(Mot(t0, t1, p, 2 if n == len(parties) - 1 else 1))
        i += lus
    return sortie
