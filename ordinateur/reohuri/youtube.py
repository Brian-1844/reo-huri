"""Sous-titres d'une vidéo YouTube (la vidéo n'est pas téléchargée)."""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from dataclasses import dataclass

_MOTIFS = [
    re.compile(r"youtu\.be/([A-Za-z0-9_-]{11})"),
    re.compile(r"[?&]v=([A-Za-z0-9_-]{11})"),
    re.compile(r"youtube\.com/(?:shorts|live|embed|v)/([A-Za-z0-9_-]{11})"),
]


def id_video(texte: str) -> str | None:
    for m in _MOTIFS:
        r = m.search(texte or "")
        if r:
            return r.group(1)
    return None


def titre(video: str) -> tuple[str, str]:
    """(titre, chaîne) par l'adresse publique oEmbed ; chaînes vides en cas d'échec."""
    try:
        url = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(
            f"https://www.youtube.com/watch?v={video}", safe="")
        with urllib.request.urlopen(url, timeout=15) as r:
            d = json.load(r)
        return d.get("title", ""), d.get("author_name", "")
    except Exception:
        return "", ""


class ErreurYouTube(Exception):
    pass


def _deno() -> str | None:
    """Chemin du moteur JavaScript Deno livré avec le programme (yt-dlp en a besoin pour YouTube)."""
    import os
    import sys
    base = getattr(sys, "_MEIPASS", "")
    nom = "deno.exe" if sys.platform == "win32" else "deno"
    if base and os.path.exists(os.path.join(base, nom)):
        return os.path.join(base, nom)
    try:
        import deno
        return deno.find_deno_bin()
    except Exception:
        return None


def _lire_json3(donnees: dict) -> list[tuple[float, float, str]]:
    """Format json3 de YouTube : events[{tStartMs, dDurationMs, segs[{utf8}]}]."""
    lignes = []
    for ev in donnees.get("events", []):
        texte = "".join(seg.get("utf8", "") for seg in ev.get("segs") or [])
        texte = texte.replace("\n", " ").strip()
        if texte:
            debut = ev.get("tStartMs", 0) / 1000.0
            lignes.append((debut, debut + ev.get("dDurationMs", 0) / 1000.0, texte))
    return lignes


LANGUES = {"en": "anglais", "fr": "français", "es": "espagnol", "pt": "portugais", "de": "allemand",
           "it": "italien", "nl": "néerlandais", "ru": "russe", "zh": "chinois", "ja": "japonais",
           "ko": "coréen", "ar": "arabe", "pl": "polonais", "ro": "roumain", "uk": "ukrainien",
           "hi": "hindi", "id": "indonésien", "tl": "tagalog", "fil": "filipino", "ty": "tahitien"}


def nom_langue(code: str) -> str:
    return LANGUES.get(code.split("-")[0], code)


@dataclass
class Piste:
    code: str            # langue : « en », « es-419 »…
    auto: bool           # sous-titres automatiques ?
    source: object       # adresse (yt-dlp) ou objet (youtube-transcript-api)


@dataclass
class Resultat:
    lignes: list         # [(début, fin, texte)]
    langue: str          # langue du texte rendu
    origine: str         # langue de la piste lue
    auto: bool           # la piste lue était-elle automatique ?
    traduit: bool        # traduite par YouTube ?

    def provenance(self) -> str:
        """Phrase écrite dans le document, pour savoir d'où vient le texte."""
        t = "sous-titres automatiques de YouTube" if self.auto else "sous-titres de l'auteur de la vidéo"
        if self.traduit:
            return (f"{t} ({nom_langue(self.origine)}), traduits en {nom_langue(self.langue)} "
                    "par la traduction automatique de YouTube")
        return f"{t} ({nom_langue(self.langue)})"


def _meme(a: str, b: str) -> bool:
    return a.split("-")[0] == b.split("-")[0]


def choisir(pistes: list[Piste], cible: str | None, parlee: str | None = None):
    """Meilleure piste : (piste, langue de traduction ou None), ou None s'il n'y en a pas.

    cible : None = langue de la vidéo, sinon « en » ou « fr ».
    Ordre : sous-titres écrits par un humain dans la langue voulue, puis
    automatiques dans cette langue, puis traduction par YouTube.
    """
    if not pistes:
        return None
    ecrites = [p for p in pistes if not p.auto]
    autos = [p for p in pistes if p.auto]
    if autos:
        origine = autos[0].code              # l'automatique suit la langue parlée
    elif parlee:
        origine = parlee
    else:
        origine = next((c for c in ("en", "fr") if any(_meme(p.code, c) for p in ecrites)), ecrites[0].code)
    voulue = cible or origine

    def trouver(liste: list[Piste], code: str):
        return (next((p for p in liste if p.code == code), None)
                or next((p for p in liste if _meme(p.code, code)), None))

    directe = trouver(ecrites, voulue) or trouver(autos, voulue)
    if directe:
        return directe, None
    base = trouver(ecrites, origine) or trouver(autos, origine) or pistes[0]
    return base, cible


def _pistes_ytdlp(info: dict) -> list[Piste]:
    """Pistes d'origine seulement : yt-dlp liste aussi, sous « en » par exemple, les
    traductions automatiques ; leur adresse contient « tlang= »."""
    pistes = []
    for auto, cle in ((False, "subtitles"), (True, "automatic_captions")):
        vues = set()
        for code, formats in (info.get(cle) or {}).items():
            url = next((f["url"] for f in formats or [] if f.get("ext") == "json3" and f.get("url")), None)
            code = code.removesuffix("-orig")
            if url and "tlang=" not in url and code not in vues and code != "live_chat":
                vues.add(code)
                pistes.append(Piste(code, auto, url))
    return pistes


def _par_ytdlp(video: str, cible: str | None) -> Resultat:
    """Sous-titres par yt-dlp (mis à jour très souvent) ; aucune vidéo n'est téléchargée."""
    import yt_dlp
    options = {"quiet": True, "no_warnings": True, "skip_download": True, "noplaylist": True,
               "socket_timeout": 30}
    chemin = _deno()
    if chemin:
        options["js_runtimes"] = {"deno": {"path": chemin}}
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(f"https://www.youtube.com/watch?v={video}", download=False)
        choix = choisir(_pistes_ytdlp(info), cible, info.get("language"))
        if choix is None:
            raise ErreurYouTube("Cette vidéo n'a pas de sous-titres.")
        piste, vers = choix
        with ydl.urlopen(piste.source + (f"&tlang={vers}" if vers else "")) as r:
            lignes = _lire_json3(json.loads(r.read().decode("utf-8")))
    if not lignes:
        raise ErreurYouTube("YouTube a renvoyé des sous-titres vides.")
    return Resultat(lignes, vers or piste.code, piste.code, piste.auto, bool(vers))


def sous_titres(video: str, cible: str | None = None) -> Resultat:
    """Sous-titres dans la langue de la vidéo (cible=None) ou en « en » / « fr ».

    Essaie yt-dlp d'abord, puis youtube-transcript-api.
    """
    try:
        return _par_ytdlp(video, cible)
    except Exception:
        return _par_api(video, cible)         # yt-dlp a échoué : autre méthode, avec ses messages


def _par_api(video: str, cible: str | None) -> Resultat:
    """Ancienne méthode : youtube-transcript-api."""
    from youtube_transcript_api import YouTubeTranscriptApi
    from youtube_transcript_api import _errors as e

    try:
        liste = YouTubeTranscriptApi().list(video)
        choix = choisir([Piste(t.language_code, t.is_generated, t) for t in liste], cible)
        if choix is None:
            raise ErreurYouTube("Cette vidéo n'a pas de sous-titres.")
        piste, vers = choix
        morceaux = (piste.source.translate(vers) if vers else piste.source).fetch()
    except (e.NotTranslatable, e.TranslationLanguageNotAvailable):
        raise ErreurYouTube("YouTube ne propose pas de traduction automatique pour cette vidéo.")
    except e.TranscriptsDisabled:
        raise ErreurYouTube("Cette vidéo n'a pas de sous-titres.")
    except (e.IpBlocked, e.RequestBlocked):
        raise ErreurYouTube("YouTube bloque temporairement les demandes depuis cette connexion. Réessayez plus tard "
                            "(les traductions automatiques sont bloquées plus vite que « Langue de la vidéo »).")
    except e.PoTokenRequired:
        raise ErreurYouTube("YouTube refuse de donner les sous-titres de cette vidéo (jeton exigé).")
    except e.VideoUnavailable:
        raise ErreurYouTube("Vidéo introuvable ou privée.")
    except e.CouldNotRetrieveTranscript as ex:
        raise ErreurYouTube("Sous-titres indisponibles : " + type(ex).__name__)
    except ErreurYouTube:
        raise
    except Exception as ex:                      # pas de réseau, réponse inattendue…
        raise ErreurYouTube(f"Connexion à YouTube impossible ({type(ex).__name__}).")
    lignes = [(float(s.start), float(s.start) + float(s.duration), s.text) for s in morceaux]
    if not any(t.strip() for _, _, t in lignes):
        raise ErreurYouTube("YouTube a renvoyé des sous-titres vides.")
    return Resultat(lignes, vers or piste.code, piste.code, piste.auto, bool(vers))
