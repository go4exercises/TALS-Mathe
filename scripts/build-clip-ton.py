#!/usr/bin/env python3
"""
Erzeugt die Tonspur zu einem Clip — lokal, offline, aus dem Sprechertext
des Drehbuchs.

Warum ueberhaupt: Die Szenendauer wird sonst aus der Wortzahl geschaetzt
(`Woerter / sprechtempo`). Mit echtem Ton ist das falsch. Dieses Skript
misst die tatsaechliche Laenge jeder Szene und schreibt sie als Feld
`dauer` ins Drehbuch zurueck — danach stimmt Bild zu Sprache exakt.

Ergebnis: **eine** MP3 je Clip, nicht eine je Szene. Der Clip synchronisiert
sie gegen seine eigene Uhr; mit einer einzigen Spur gibt es nichts zu
verketten und kein Stolpern an den Szenengrenzen. Die Sprache jeder Szene
sitzt an `Szenenstart + vorlauf`, dazwischen ist Stille.

    export PIPER_MODELL=/pfad/de_DE-thorsten-high.onnx
    python3 scripts/build-clip-ton.py g2-2a-parametergleichung-drei-faelle
    python3 scripts/build-clips.py    g2-2a-parametergleichung-drei-faelle

Der zweite Aufruf ist noetig: Dieses Skript aendert nur das Drehbuch und
legt die Tonspur ab, gebaut wird der Clip weiterhin von build-clips.py.

Teilvertonung: `--szenen 2,5` spricht nur diese Szenen neu (Nummern ab 1,
wie die Ausgabe sie zaehlt). Die uebrigen behalten ihren Ton aus der
bisherigen Spur ton/<clip>.mp3 und ihre `dauer` — Piper klingt bei jedem
Lauf etwas anders, so bleibt Gehoertes gehoert. Voraussetzung: Die Spur
passt noch zum Drehbuch (keine Szene eingefuegt, keine `dauer` von Hand
geaendert); sonst bricht das Skript ab. Ohne den Schalter alles wie bisher.

Neuer Text (seit 01.01.2027): Jede Vertonung haelt in ton/texte.json fest,
welcher Text gesprochen wurde. `--szenen neu` spricht genau die Szenen, deren
Text sich seither geaendert hat; fehlt bei `--szenen 2,5` eine solche Szene,
bricht das Skript ab. Ohne Piper laufen `--pruefen` (nennt geaenderte Texte
und lange Stille am Szenenende, ohne Clipnamen fuer alle Clips) und
`--merken` (haelt den heutigen Text als gesprochen fest).

Voraussetzungen (nicht im Repo, bewusst):
  pip install piper-tts soundfile
  Stimme: rhasspy/piper-voices, de/de_DE/thorsten/high  (Datensatz CC0)
Lizenzlage in HOWTO-clips.md, Abschnitt «Ton».
"""

import argparse
import fcntl
import glob
import json
import os
import subprocess
import sys
import tempfile
from collections import OrderedDict

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIPS = os.path.join(WURZEL, "clips")
TON = os.path.join(CLIPS, "ton")

sys.path.insert(0, os.path.join(WURZEL, "scripts"))


def lade_generator():
    """szenen_planen aus build-clips.py wiederverwenden statt nachbauen —
    sonst laufen die beiden Zeitrechnungen frueher oder spaeter auseinander."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "buildclips", os.path.join(WURZEL, "scripts", "build-clips.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ---------------------------------------------------------------- Aussprache
# Fremdwoerter, die die Stimme falsch liest, bekommen eine feste Lautschrift
# (Piper nimmt IPA zwischen [[ und ]]). Getauscht wird nur im Text, der an
# Piper geht — Drehbuch, Transkript und Suchindex behalten die Schreibweise.
# Gilt auch in Zusammensetzungen (Milliampere, Amperemeter).
# Alles nach Hoerproben entschieden (Auftraggeber, 27.09.2026).
#
# 1. Wortstaemme -> Lautschrift. Gross/klein egal, nur am Wortanfang oder
#    nach einer Einheiten-Vorsilbe (sonst traefe «ampere» auch
#    «Schlamperei»); Zusammensetzungen greifen mit (Amperemeter).
AUSSPRACHE = [
    ("ampere", "ampˈɛːɾ"),              # bisher «AM-pe-re»
    ("coulomb", "kulˈoː"),              # bisher «KUH-lomp»; Nasal kennt die Stimme kaum
    ("joule", "dʒˈuːl"),                # bisher «Juh-le»
    ("pascal", "paskˈal"),              # bisher «PAS-kal»
    ("hertz", "hˈɛɾts"),                # «Kilohertz» verlor sonst das h
    ("boyle", "bˈɔɪl"),                 # bisher «Böh-le»
    ("mariotte", "maɾjˈɔt"),            # bisher «MAri-o-te»
    ("gay-lussac", "ɡeːlyːsˈak"),       # «Gee-lüü-SACK», langes ee und üü
    ("hooke", "hˈʊk"),                  # bisher «Hoo-ke»
    ("pythagoras", "pytˈɑːɡoːras"),     # bisher «PÜ-tagoras»
    ("laserpointer", "lˈeːzɐpɔɪntɐ"),   # bisher «Laaser-po-inter»
    ("spraydose", "ʃprˈeːdoːzə"),       # bisher «Schprei-dose»
    ("isotherm", "iːzoːtˈɛɾm"),         # bisher «I-sotterm»
    ("isobar", "iːzoːbˈɑːɾ"),           # bisher «I-sobar»
    ("photonen", "foːtˈoːnən"),         # sonst ohne Hauptbetonung
    ("zentripetal", "tsɛntɾipeːtˈɑːl"),  # sonst englisch «Sentraipt-oh…»
    # Nach Hoerproben 28.09.2026, in Saetzen aus beiden Repos (bisher meist
    # falsche Hauptbetonung)
    ("hypotenuse", "hypoːteːnˈuːzə"),
    ("logarithmus", "loːɡarˈɪtmʊs"),
    ("logarithmen", "loːɡarˈɪtmən"),
    ("definitions", "deːfiːniːtsjˈoːns"),
    ("funktions", "fʊŋktsjˈoːns"),
    ("äquivalenz", "ɛkviːvaːlˈɛnts"),
    ("sechstel", "zˈɛkstəl"),               # bisher «Sechs-TEEL»
    ("achsenabschnitt", "ˈaksənapʃnɪt"),
    ("komponentenweise", "kɔmpoːnˈɛntənvaɪzə"),
    ("mantisse", "mantˈɪsə"),
    ("exponentielles", "ɛkspoːnɛntsjˈɛləs"),
    ("exponential", "ɛkspoːnɛntsjˈɑːl"),
    ("exakte", "ɛksˈaktə"),                 # vor «exakt», sonst [[…]]e
    ("exakt", "ɛksˈakt"),
    ("hyperbel", "hypˈɛɾbəl"),
    ("gegenkathete", "ɡˈeːɡənkateːtə"),    # bisher «KA-te-te», kurz und verschluckt
    ("ankathete", "ˈankateːtə"),
    ("kathete", "katˈeːtə"),
    ("arkustangens", "ˈaɾkʊstˌaŋɡɛns"),    # vor «tangens»; bisher «TANG-ens» ohne g
    ("tangens", "tˈaŋɡɛns"),
    ("vertippt", "fɛɾtˈɪpt"),
    ("varianz", "vaɾiˈants"),
    ("variablenmenü", "vaɾiˈɑːblənmeːnˌyː"),
    ("untermenüs", "ˈʊntɐmeːnˌyːs"),       # «Menü» immer hinten betont (me-NÜ);
    ("untermenü", "ˈʊntɐmeːnˌyː"),         # bisher «Menüs» vorne, «Menü» hinten
    ("menüs", "meːnˈyːs"),                 # vor «menü», sonst [[…]]s
    ("menü", "meːnˈyː"),
    ("variablentaste", "vaɾiˈɑːbləntastə"),
    ("extremwerten", "ɛkstrˈeːmveːɾtən"),
    ("clear", "klˈiːɐ"),                    # Taste des TI-30X
    ("round", "rˈaʊnt"),
    ("domain", "doːmˈeːn"),
    # Nach Hoerprobe 28.09.2026 (Woerter aus den 6.1-Clips)
    ("oktave", "ɔktˈaːvə"),                # bisher «OK-tave»
    ("ellipsen", "ɛlˈɪpsən"),              # bisher «EL-lip-zen», stimmhaftes s
    ("ellipse", "ɛlˈɪpsə"),
    ("longitudinal", "lɔŋɡiːtuːdiːnˈaːl"), # Betonung auf «-nal», nicht auf «-welle»
    ("laser", "lˈeːzɐ"),                   # wie «Laserpointer»; allein sonst englisch
    ("orange", "oɾˈɑ̃ːʒə"),                 # bisher «O-rang-e»
    ("radio", "ɾˈaːdioː"),                 # Radiowellen: Betonung auf «Ra-»
    ("elektromagnetisch", "eːlɛktɾoːmaɡnˈeːtɪʃ"),
    # Nach Hoerprobe 28.09.2026 (Woerter aus den Vorwissen-Clips)
    ("glacé", "ɡlasˈeː"),                  # bisher «Gla-KEE»
    ("caesium", "tsˈɛːziʊm"),              # bisher «KÄ-sium»
    ("cäsium", "tsˈɛːziʊm"),
    ("granit", "ɡɾanˈiːt"),                # bisher kurzes i
    ("candela", "kandˈeːla"),              # bisher «KAN-dela»
    # Nach Hoerprobe 10.10.2026 (drei Runden, Woerter aus Mathe, Sek1, Physik)
    ("amontons", "amɔ̃tˈɔ̃"),               # franzoesisch nasal; bisher «A-mon-tons»
    ("isochor", "iːzoːxˈoːɐ"),             # Schweizer ch, Betonung hinten; bisher «I-so-kor»
    ("glycerin", "ɡlytsəʁˈiːn"),           # «Glyzerin»; bisher «Glygerin»
    ("stimulierte", "ʃtiːmuːlˈiːɐtə"),     # «scht» deutlich; bisher kaum hoerbar
    ("kacheln", "kˈaxːəln"),               # langes Schweizer ch; Whisper hoerte «Karren»
    ("kachel", "kˈaxːəl"),
    ("parts per million", "pˈaːɐts pœːɐ mˈɪljən"),  # Erklaerung zu «ppm» (Physik)
]
# Nicht geaendert, weil die bisherige Lesart besser klang: Archimedes,
# Perihel, Parabel, MathPrint, Asymptote, Mikrometer, Mikro; Volumen, linear
# und Erdbeschleunigung (28.09.2026 in Saetzen aus beiden Repos angehoert);
# Transversal, Niveau, Photon; Gneis, Basalt, Lumen, Milliarden, Elementar-
# ladung, Einholzeit, Gegenrechnung, Sonnenstunde, Marktstand, Kohlenstoff,
# Stickstoff (alle 28.09.2026). Nach Hoerprobe 10.10.2026 ebenfalls wie bisher: x s,
# y s, Symmetrieachse, Kathete, subtrahiert, Ueberstand, Hauptnenner, Fuenftel,
# Zweiklammersatz, rueckwaerts, Anomalie, Davos, Anders, UKW, Lambda, Neon, Helium,
# Phasengeschwindigkeit, Laserstrahl; «Komma» in Dezimalzahlen bleibt «Komma».
#
# 2. Abkuerzungen, die buchstabiert werden: nur in exakt dieser Schreibung
#    als ganzes Wort (sonst traefe «SI» auch «si» in anderen Woertern).
ABKUERZUNGEN = [
    ("FI", "ɛfˈiː"),                    # bisher «Fie»
    ("LED", "ɛleːdˈeː"),                # bisher «Leet»
    ("COP", "tseːoːpˈeː"),              # bisher «Kop»
    ("SI", "ɛsˈiː"),                    # bisher «Sie»
    ("EE", "eːˈeː"),                    # Tasten des TI-30X (Mathe, 28.09.2026)
    ("HY", "haːˈʏpsɪlɔn"),
    ("NAMES", "nˈeːms"),
    ("UNITS", "jˈuːnɪts"),
    ("Pfactor", "pˈeːfɛktɐ"),
    ("My", "mˈyː"),                     # Reibungszahl μ; bisher englisch «Mai»
]
# 3. Einfache Worttausche, wo keine Lautschrift noetig ist.
TAUSCH = [
    ("achthundert", "acht hundert"),    # sonst «acht-undert», auch in tausendachthundert…
    ("Newtonmeter", "Newton-Meter"),    # sonst englisch «Njuten-mieter»
    ("Lageenergie", "Lage-Energie"),    # sonst «Lag-energie»
    ("TI-30X", "T-I 30X"),              # Lautschrift vor «-30X» hiesse «minus dreissig»
    # Wortfuge: In Zusammensetzungen las die Stimme «s-t»/«s-p» statt «scht»/
    # «schp» (Waerme-s-trahlung). Der Bindestrich zeigt ihr die Fuge. Nach
    # Hoerprobe 28.09.2026 nur diese Woerter; Widerstand, Kilowattstunde,
    # Normzustand, Brennstoff, Meeresspiegel u. a. klangen ohne besser.
    ("Wärmestrahlung", "Wärme-strahlung"),
    ("Gammastrahlung", "Gamma-strahlung"),
    ("Nachkommastelle", "Nachkomma-stelle"),   # auch «…stellen»
    ("Zahlenstrahl", "Zahlen-strahl"),          # auch «…strahlen»
    ("Häufigkeitsspalte", "Häufigkeits-spalte"),
    ("Bewegungszustand", "Bewegungszu-stand"),
    ("Tabellendichte", "Tabellen-dichte"),     # bisher «Tabellen-digge»
    ("Normdichte", "Norm-dichte"),
    ("Kommastelle", "Komma-stelle"),           # auch «…stellen»; «Nachkommastelle» steht oben
    # Nach Hoerprobe 10.10.2026: Betonung auf dem zweiten Teil hoerbar machen
    ("Korrekturglied", "Korrektur-Glied"),     # bisher «-tur» verschluckt
    ("Arkussinus", "Arkus-Sinus"),             # bisher «Sinus» verschluckt; Arkustangens bleibt (Tabelle oben)
]
VORSILBEN = r"(?:milli|mikro|nano|zenti|dezi|hekto|kilo|mega|giga)?"


def aussprache(text):
    """Setzt Lautschrift und Worttausche ein. Falle: Folgt ein Satzzeichen
    direkt auf ]], verschluckt Piper es und klebt das naechste Wort an
    («ampˈɛːɾdan», ohne Satzpause). Darum wandert ein Satzzeichen mit in die
    Klammer."""
    import re

    def klammer(ipa, nach, zeichen):
        if nach:                           # Amperemeter: Satzzeichen hinter dem Rest
            return "[[" + ipa + "]]" + nach + zeichen
        return "[[" + ipa + zeichen + "]]"

    for alt, neu_ in TAUSCH:
        text = re.sub(alt, neu_, text, flags=re.I) if alt.islower() else text.replace(alt, neu_)
    for wort, ipa in AUSSPRACHE:
        muster = re.compile(r"\b(%s)(%s)([^\W\d_]*)([.,;:!?]*)" % (VORSILBEN, re.escape(wort)), re.I)
        text = muster.sub(lambda m: m.group(1) + klammer(ipa, m.group(3), m.group(4)), text)
    for abk, ipa in ABKUERZUNGEN:
        muster = re.compile(r"\b%s\b([.,;:!?]*)" % re.escape(abk))
        text = muster.sub(lambda m: klammer(ipa, "", m.group(1)), text)
    return text


def sprich(piper, modell, text, ziel):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False,
                                     encoding="utf-8") as f:
        f.write(text)
        quelle = f.name
    try:
        r = subprocess.run(piper + ["-m", modell, "-i", quelle, "-f", ziel],
                           capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"piper ist gescheitert:\n{r.stderr[-800:]}")
    finally:
        os.unlink(quelle)


# ---------------------------------------------------------------- Gesprochener Text
def texte_merken(bc, name, szenen=None, fragen=None, alle_fragen=False):
    """Kennungen der eben gesprochenen Texte nach ton/texte.json. Gesperrt, weil zwei Vertonungen
    gleichzeitig laufen duerfen; je Clip eine Zeile, damit ein Diff lesbar bleibt."""
    pfad = os.path.join(TON, "texte.json")
    with open(pfad, "a+", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        stand = bc.ton_stand()
        e = stand.setdefault(name, {})
        if szenen is not None:
            e["szenen"] = [bc.kennung(t) for t in szenen]
        if fragen is not None:
            e["fragen"] = dict({} if alle_fragen else e.get("fragen", {}), **{k: bc.kennung(t) for k, t in fragen.items()})
        f.seek(0)
        f.truncate()
        f.write("{\n" + ",\n".join("%s: %s" % (json.dumps(n), json.dumps(stand[n], sort_keys=True))
                                   for n in sorted(stand)) + "\n}\n")


STILLE = 4.0          # s zwischen dem letzten Wort und dem Szenenende, ab denen gemeldet wird


def stille(nr, sz, still, letzte):
    """Lange Stille am Szenenende: meist steht die letzte Einblendung lange nach dem letzten Wort."""
    return [] if still <= STILLE else [
        f"  [HINWEIS] Szene {nr} ({sz.get('name', '')}): {still:.1f} s Stille nach dem letzten Wort, "
        f"letzte Einblendung bei {letzte:.1f} s"]


def drehbuecher(name):
    pfade = [os.path.join(CLIPS, name.removesuffix(".json") + ".json")] if name else sorted(
        p for p in glob.glob(os.path.join(CLIPS, "*.json")) if os.path.basename(p) not in ("clips.json", "vorlage.json"))
    for p in pfade:
        if not os.path.exists(p):
            sys.exit(f"Drehbuch nicht gefunden: {p}")
        dreh = json.load(open(p, encoding="utf-8"))
        if os.path.exists(os.path.join(TON, dreh.get("dateiname", "") + ".mp3")):
            yield dreh


def pruefen(bc, name):
    """--pruefen: geaenderte Texte und lange Stille, ohne zu sprechen. Exit 1 bei geaendertem Text."""
    import numpy as np
    import soundfile as sf
    stand, offen, ohne, n = bc.ton_stand(), 0, 0, 0
    for dreh in drehbuecher(name):
        n += 1
        szenen, fragen = bc.ton_geaendert(dreh, stand)
        offen += bool(szenen or fragen)
        ohne += "szenen" not in stand.get(dreh["dateiname"], {})
        zeilen = ([f"  [NEUER TEXT] Szenen {','.join(map(str, szenen))}"] if szenen else []) \
            + ([f"  [NEUER TEXT] Fragen {','.join(fragen)}"] if fragen else [])
        spur, rate = sf.read(os.path.join(TON, dreh["dateiname"] + ".mp3"), dtype="float32")
        for i, p in enumerate(bc.szenen_planen(dreh)[0]):
            a = int(p["start"] * rate)
            laut = np.nonzero(np.abs(spur[a:a + int(p["dauer"] * rate)]) > 0.01)[0]
            if len(laut):
                zeilen += stille(i + 1, p["sz"], p["dauer"] - laut[-1] / rate, max(p["eintritte"] or [0.0]))
        if zeilen:
            print("\n".join([dreh["dateiname"]] + zeilen))
    print(f"\n  {n} vertonte Clips, {offen} mit neuem Text, {ohne} ohne Eintrag in texte.json.")
    sys.exit(1 if offen else 0)


def merken(bc, name):
    for dreh in drehbuecher(name):
        fragen = {f"f{i}-{schl}": text for i, F in enumerate(dreh.get("fragen", []))
                  for schl, _, text in bc.fragen_texte(F)
                  if os.path.exists(os.path.join(TON, bc.fragen_tondatei(dreh["dateiname"], i, schl)))}
        texte_merken(bc, dreh["dateiname"], [sz.get("sprecher") for sz in dreh["szenen"]], fragen or None, True)


def alte_spur(dreh, bc, angabe, sf):
    """Fuer --szenen: Auswahl pruefen und die bisherige Spur laden, samt dem
    Szenenplan, nach dem sie gebaut wurde (die Dauern im Drehbuch)."""
    n = len(dreh["szenen"])
    try:
        neu = {int(t) - 1 for t in angabe.split(",") if t.strip()}
    except ValueError:
        sys.exit(f"--szenen erwartet Nummern wie 2,5, nicht «{angabe}».")
    if not neu or min(neu) < 0 or max(neu) >= n:
        sys.exit(f"--szenen: Nummern von 1 bis {n}.")
    ohne = [i + 1 for i, sz in enumerate(dreh["szenen"]) if i not in neu and "dauer" not in sz]
    if ohne:
        sys.exit(f"--szenen: Szene {ohne} hat keine dauer — erst ganz vertonen.")
    mp3 = os.path.join(TON, dreh["dateiname"] + ".mp3")
    if not os.path.exists(mp3):
        sys.exit(f"--szenen: keine bisherige Spur {os.path.relpath(mp3, WURZEL)}.")
    spur, rate = sf.read(mp3, dtype="float32")
    if spur.ndim > 1:
        spur = spur.mean(1)
    plan, gesamt = bc.szenen_planen(dreh)
    if abs(len(spur) / rate - gesamt) > 0.05:
        sys.exit(f"--szenen: Spur {len(spur) / rate:.2f} s, Drehbuch {gesamt:.2f} s — "
                 "passt nicht mehr zusammen, erst ganz vertonen.")
    return {"neu": neu, "spur": spur, "rate": rate, "plan": plan}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip", nargs="?", help="Drehbuch ohne .json (nur bei --pruefen und --merken weglassbar: alle)")
    ap.add_argument("--modell", default=os.environ.get("PIPER_MODELL", ""),
                    help="Pfad zur .onnx-Stimme (oder Umgebung PIPER_MODELL)")
    ap.add_argument("--piper", default=os.environ.get("PIPER_CMD", "piper"),
                    help="Aufruf von piper (oder Umgebung PIPER_CMD)")
    ap.add_argument("--qualitaet", type=float, default=0.5,
                    help="MP3-Kompression 0.0 (gross) bis 1.0 (klein)")
    ap.add_argument("--szenen", default="",
                    help="nur diese Szenen neu sprechen, z. B. 2,5 (ab 1); die "
                         "uebrigen behalten Ton und dauer aus der bisherigen Spur; "
                         "«neu»: alle mit geaendertem Text")
    ap.add_argument("--pruefen", action="store_true",
                    help="nichts sprechen: geaenderte Texte und lange Stille melden")
    ap.add_argument("--merken", action="store_true",
                    help="nichts sprechen: den heutigen Text als gesprochen festhalten")
    a = ap.parse_args()

    if a.merken:
        merken(lade_generator(), a.clip)
    if a.pruefen:
        pruefen(lade_generator(), a.clip)
    if a.merken:
        return
    if not a.clip:
        ap.error("clip fehlt")
    if not a.modell or not os.path.exists(a.modell):
        sys.exit("Stimmmodell fehlt — --modell setzen oder PIPER_MODELL exportieren.")
    try:
        import numpy as np
        import soundfile as sf
    except ImportError as e:
        sys.exit(f"{e} — `pip install soundfile` fehlt.")

    pfad = os.path.join(CLIPS, a.clip.removesuffix(".json") + ".json")
    if not os.path.exists(pfad):
        sys.exit(f"Drehbuch nicht gefunden: {pfad}")
    dreh = json.load(open(pfad, encoding="utf-8"), object_pairs_hook=OrderedDict)
    bc = lade_generator()
    piper = a.piper.split()
    offen = bc.ton_geaendert(dreh, bc.ton_stand())[0]
    if a.szenen == "neu":
        if not offen:
            sys.exit("--szenen neu: kein Sprechertext geaendert seit der letzten Vertonung.")
        a.szenen = ",".join(map(str, offen))
    alt = alte_spur(dreh, bc, a.szenen, sf) if a.szenen else None
    if alt and {i - 1 for i in offen} - alt["neu"]:
        sys.exit(f"--szenen: auch Szene {[i for i in offen if i - 1 not in alt['neu']]} hat neuen Text seit der "
                 "letzten Vertonung — mitnennen oder `--szenen neu`.")

    # ---- Schritt 1: sprechen und messen ------------------------------
    stuecke = {}
    with tempfile.TemporaryDirectory() as tmp:
        for i, sz in enumerate(dreh["szenen"]):
            text = (sz.get("sprecher") or "").strip()
            if not text or (alt and i not in alt["neu"]):
                continue
            w = os.path.join(tmp, f"{i}.wav")
            sprich(piper, a.modell, aussprache(text), w)
            daten, sr = sf.read(w, dtype="float32")
            stuecke[i] = (daten, sr)
            print(f"  Szene {i+1}: {len(daten)/sr:6.2f} s   {text[:52]}")

        if alt:
            rate = alt["rate"]
            if any(sr != rate for _, sr in stuecke.values()):
                sys.exit("Abtastrate der neuen Stuecke passt nicht zur alten Spur.")
            # Kopfraum wie unten, aber nur fuer die neuen Stuecke: Die alte
            # Spur hat ihren schon, ein zweites Absenken machte sie leiser.
            # Piper liefert jeden Satz mit Spitze 1.0, der Faktor ist also
            # derselbe wie beim ganzen Lauf.
            spitze = max([float(np.abs(d).max()) for d, _ in stuecke.values()] or [0.0])
            if spitze > 0.95:
                for d, _ in stuecke.values():
                    d *= 0.95 / spitze
        elif not stuecke:
            sys.exit("Keine sprecher-Texte im Drehbuch.")
        else:
            rate = stuecke[next(iter(stuecke))][1]

        # ---- Schritt 2: gemessene Dauer ins Drehbuch ------------------
        vorlauf = bc.STD["vorlauf"]
        takt = dreh.get("takt", bc.STD["takt"])
        nachlauf = dreh.get("nachlauf", bc.STD["nachlauf"])
        for i, sz in enumerate(dreh["szenen"]):
            if alt and i not in alt["neu"]:
                continue                  # dauer bleibt, Ton kommt aus der alten Spur
            letzte = max([el.get("ein", vorlauf + k * takt)
                          for k, el in enumerate(sz.get("elemente", []))] or [0.0])
            noetig = letzte + nachlauf
            if i in stuecke:
                daten, sr = stuecke[i]
                noetig = max(noetig, vorlauf + len(daten) / sr + 0.8)
            sz["dauer"] = round(max(noetig, 3.0), 2)
            if i in stuecke:
                for z in stille(i + 1, sz, sz["dauer"] - vorlauf - len(daten) / sr, letzte):
                    print(z)
        json.dump(dreh, open(pfad, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)

        # ---- Schritt 3: eine Spur, Sprache an die Szenenstarts --------
        plan, gesamt = bc.szenen_planen(dreh)
        spur = np.zeros(int(round(gesamt * rate)) + rate, dtype="float32")
        for i, p in enumerate(plan):
            if alt and i not in alt["neu"]:
                # ganze alte Szene samt Stille, Lage aus dem alten Plan
                a0 = int(round(alt["plan"][i]["start"] * rate))
                stueck = alt["spur"][a0:a0 + int(round(p["dauer"] * rate))]
                ab = int(round(p["start"] * rate))
                spur[ab:ab + len(stueck)] += stueck
                continue
            if i not in stuecke:
                continue
            daten, _ = stuecke[i]
            ab = int(round((p["start"] + vorlauf) * rate))
            spur[ab:ab + len(daten)] += daten

        # Kopfraum: Piper steuert einzelne Saetze bis an die Grenze aus,
        # und der MP3-Encoder ueberschwingt leicht. Ohne das zerrt es.
        # (Bei --szenen schon oben, nur fuer die neuen Stuecke.)
        spitze = float(np.abs(spur).max())
        if spitze > 0.95 and not alt:
            spur *= 0.95 / spitze

        os.makedirs(TON, exist_ok=True)
        ziel = os.path.join(TON, dreh["dateiname"] + ".mp3")
        sf.write(ziel, spur[:int(round(gesamt * rate))], rate,
                 format="MP3", compression_level=a.qualitaet)
        texte_merken(bc, dreh["dateiname"], [sz.get("sprecher") for sz in dreh["szenen"]])

    kb = os.path.getsize(ziel) / 1024
    print(f"\n  {os.path.relpath(ziel, WURZEL)}  —  {gesamt:.1f} s, {kb:.0f} kB")
    print(f"  Dauern im Drehbuch aktualisiert. Jetzt: "
          f"python3 scripts/build-clips.py {dreh['dateiname']}")


if __name__ == "__main__":
    main()
