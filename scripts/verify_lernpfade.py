#!/usr/bin/env python3
r"""Selbsttest der Lernpfade (scripts/lernpfad_*.py), im Pre-Flight aufgerufen.

Drei voneinander unabhängige Rechnungen je Teilaufgabe:
  1. pruefung (Python, aus dem Auftrag gebildet) gegen das Resultat, das hier aus seinem LaTeX ausgewertet wird.
  2. Jede Gleichung und Ungleichung in Aufgabe, Resultat und Lösungsweg wird aus dem LaTeX nachgerechnet, bei Variablen
     an mehreren Stellen. Gerundete Werte müssen auf die gezeigten Stellen stimmen.
     Terme ohne Gleichheitszeichen (Aufgabe, abgesetzte Zeilen) müssen den Wert der pruefung haben.
  3. Jede Rechnereingabe [[Eingabe|Anzeige]] wird ausgerechnet und mit der Anzeige verglichen.
Dazu Umfang (UMFANG), Pflichtfelder, eindeutige ids, kein ß, kein Dezimalkomma.
Was sich nicht auswerten lässt, wird gezählt und mit --offen gezeigt; der Zähler darf nicht über OFFEN_MAX steigen, sonst
würde ein unlesbarer Ausdruck still als geprüft gelten.

  python3 scripts/verify_lernpfade.py [--offen]
  python3 scripts/verify_lernpfade.py --gegenprobe   verfälscht jede Ziffer einzeln und zeigt, was der Test nicht merkt
                                                     (nach dem Bau von Hand aufrufen, nicht im Pre-Flight)
"""
import importlib
import itertools
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
PFADE = ['s1_3']
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, Abweichung bis 10 % erlaubt
UMFANG = {'s1_3': {('kern', '1.3-1'): 73, ('kern', '1.3-2'): 33, ('kern', '1.3-3'): 17,
                   ('vertiefung', '1.3-1'): 8, ('vertiefung', '1.3-2'): 10, ('vertiefung', '1.3-3'): 5,
                   ('zusatz', '1.3-1'): 2, ('zusatz', '1.3-2'): 4, ('zusatz', '1.3-3'): 2, ('anwendung', ''): 16}}
OFFEN_MAX = {'s1_3': 0}
PFLICHT = ('id', 'kompetenz', 'stufe', 'titel', 'rechner', 'auftrag', 'teile')
MATHE = re.compile(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', re.S)
fehler, offen, zahl = [], [], dict(relationen=0, resultate=0, rechner=0)


# ── LaTeX lesen ───────────────────────────────────────────────────────────────────────────────────
class Unlesbar(Exception):
    pass


FUNKTION = {'\\lg': math.log10, '\\ln': math.log}
TOKEN = re.compile(r'\\[a-zA-Z]+|\\%|\d+(?:\.\d+)?|[a-zA-Z]|[-+()^_{}\[\]:=|]')


def zerlege(s):
    s = re.sub(r'\\frac\{\\text\{km\}\}\{\\text\{s\}\}', '', s)
    s = re.sub(r'°?\\text\{[^}]*\}', '', s)
    s = re.sub(r'(?<=\d)\\,(?=\d)', '', s)                       # 10\,000
    s = re.sub(r'\\left|\\right|\\[,;!]|\s', lambda m: ' ' if m.group(0).isspace() else '', s)
    tok, i = [], 0
    while i < len(s):
        if s[i] == ' ':
            i += 1
            continue
        m = TOKEN.match(s, i)
        if not m:
            raise Unlesbar(s[i:i + 12])
        tok.append(m.group(0))
        i = m.end()
    return tok


class Leser:
    """Absteigender Leser für Terme: + - · : Brüche, Wurzeln, Potenzen, log, lg, ln, Variablen mit Index."""
    def __init__(self, tok, env):
        self.t, self.i, self.env = tok, 0, env

    def da(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def nimm(self, was=None):
        x = self.da()
        if x is None or (was and x != was):
            raise Unlesbar(f'{was or "Ausdruck"} erwartet, da ist {x}')
        self.i += 1
        return x

    def summe(self):
        v = -self.produkt() if self.da() == '-' and self.nimm() else self.produkt()
        while self.da() in ('+', '-'):
            v = v + self.produkt() if self.nimm() == '+' else v - self.produkt()
        return v

    def produkt(self):
        v = self.potenz()
        while True:
            x = self.da()
            if x == '\\cdot':
                self.nimm()
                v *= self.potenz()
            elif x == ':':
                self.nimm()
                v /= self.potenz()
            elif x == '\\%':
                self.nimm()
                v /= 100
            elif x and (x == '(' or x in ('\\frac', '\\sqrt', '\\log', '\\lg', '\\ln') or x[0].isalnum()):
                v *= self.potenz()
            else:
                return v

    def potenz(self):
        v = self.grund()
        if self.da() == '^':
            self.nimm()
            v = v ** self.gruppe()
        return v

    def gruppe(self):
        if self.da() == '{':
            self.nimm()
            v = self.summe()
            self.nimm('}')
            return v
        x = self.nimm()
        if x[0].isdigit() and len(x) > 1:                        # 10^12 setzt nur die 1 hoch
            raise Unlesbar(f'^{x} ohne Klammer')
        return float(x) if x[0].isdigit() else self.variable(x)

    def variable(self, x):
        if x == 'e':
            return math.e
        if self.da() == '_':
            self.nimm()
            x += '_' + self.nimm()
        if x not in self.env:
            raise Unlesbar(f'unbekannt: {x}')
        return self.env[x]

    def grund(self):
        x = self.nimm()
        if x[0].isdigit():
            return float(x)
        if x == '-':
            return -self.potenz()
        if x == '(':
            v = self.summe()
            self.nimm(')')
            return v
        if x == '\\frac':
            z = self.gruppe()
            return z / self.gruppe()
        if x == '\\sqrt':
            n = 2
            if self.da() == '[':
                self.nimm()
                n = self.summe()
                self.nimm(']')
            return self.gruppe() ** (1 / n)
        if x == '\\log':
            self.nimm('_')
            b = self.gruppe()
            self.nimm('(')
            v = self.summe()
            self.nimm(')')
            return math.log(v) / math.log(b)
        if x in FUNKTION:
            self.nimm('(')
            v = self.summe()
            self.nimm(')')
            return FUNKTION[x](v)
        if x.isalpha() and len(x) == 1:
            return self.variable(x)
        raise Unlesbar(x)


def wert(tex, env):
    leser = Leser(zerlege(tex), env)
    v = leser.summe()
    if leser.da() is not None:
        raise Unlesbar(f'Rest ab {leser.da()}')
    if isinstance(v, complex):
        raise ValueError('komplex')
    return v


# ── Vergleichen ───────────────────────────────────────────────────────────────────────────────────
def gleich(a, b, tol=1e-9):
    return abs(a - b) <= max(1e-12, tol * max(abs(a), abs(b)))


def stellen(tex):
    """Rundungsschranke einer gezeigten Dezimalzahl, auch m · 10^k und Prozent; None, wenn es ein Term ist."""
    s = re.sub(r'\\frac\{\\text\{km\}\}\{\\text\{s\}\}|\\text\{[^}]*\}|\\[,;!]|\s', '', tex)
    m = re.fullmatch(r'-?\d+(?:\.(\d+))?(\\%)?', s)
    return 0.5000001 * 10 ** -len(m.group(1) or '') / (100 if m.group(2) else 1) if m else None


REL = re.compile(r'(\\approx|\\neq|\\lt(?![a-z])|\\gt(?![a-z])|=)')


def aussagen(tex):
    """Aussagen einer Formel: an \\iff, «und», «oder» und Strichpunkt getrennt, nur die mit Relationszeichen."""
    return [a for a in re.split(r'\\iff|\\text\{ (?:oder|und) \}|;|(?<!\\),', tex) if REL.search(a)]


def kette_stimmt(tex, env):
    """a = b \\approx c \\lt d: jedes Glied gegen das vorige; nach \\approx mit der Rundung des gezeigten Werts."""
    teile = REL.split(tex)
    if not teile[0].strip():
        teile = ['', *teile[1:]]                                 # Zeile, die mit = beginnt: Anschluss an die vorige
    glieder, zeichen = teile[0::2], teile[1::2]
    if not glieder[0].strip():
        glieder, zeichen = glieder[1:], zeichen[1:]
    if len(glieder) < 2:
        wert(glieder[0], env)
        return True
    werte = [wert(g, env) for g in glieder]
    genau, rund = werte[0], 0.0
    for z, g, v in zip(zeichen, glieder[1:], werte[1:]):
        tol = max(1e-12, 1e-9 * max(abs(genau), abs(v))) + rund
        if z == '\\approx':
            s = stellen(g)
            schranke = s if s is not None else 0.01 * max(abs(genau), 1e-12)
            if abs(genau - v) > schranke + 1e-12 + rund:
                return False
            rund = max(rund, schranke)
            continue
        ok = {'=': abs(genau - v) <= tol, '\\neq': abs(genau - v) > tol, '\\lt': genau < v, '\\gt': genau > v}[z]
        if not ok:
            return False
        genau = v
    return True


def undefiniert(ausdruck):
    try:
        eval(ausdruck, dict(NAMEN))
    except (ValueError, ZeroDivisionError):
        return True
    return False


NAMEN = dict(log=lambda b, x: math.log(x) / math.log(b), lg=math.log10, ln=math.log, sqrt=math.sqrt, e=math.e, ceil=math.ceil,
             wurzel=lambda n, x: x ** (1 / n), gleich=gleich, undefiniert=undefiniert, round=round)


def proben(quelle, bedingung, n=6):
    """Zufällige positive Werte für alle Variablen in quelle, die die Bedingung erfüllen (fester Startwert)."""
    text = re.sub(r"'[^']*'", '', quelle)
    namen = sorted(set(re.findall(r'\b[a-zA-Z](?:_\d)?\b', text)) - {'e'})
    if not namen:
        return [{}]
    wurf, treffer = random.Random(13), []
    for _ in range(20000):
        env = {k: wurf.uniform(0.3, 9) for k in namen}
        if any(abs(v - 1) < 0.05 for v in env.values()) or (bedingung and not eval(bedingung, dict(NAMEN), env)):
            continue
        treffer.append(env)
        if len(treffer) == n:
            return treffer
    raise SystemExit(f'keine Probe erfüllt «{bedingung}»')


def rechnereingabe(s):
    s = (s.replace('÷', '/').replace('×', '*').replace('^', '**'))
    s = re.sub(r'\be\*\*', 'math.e**', s)
    return eval(re.sub(r'\bln\(', 'math.log(', re.sub(r'\blog\(', 'math.log10(', s)), {'math': math})


# ── Eine Teilaufgabe ──────────────────────────────────────────────────────────────────────────────
def formeln(t):
    return [a or b for a, b in MATHE.findall(t)]


def teil_pruefen(a, wo, t):
    melde = lambda m: fehler.append(f'{wo}: {m}')
    bed = t.get('bedingung') or a.get('bedingung')
    texvars = ' '.join(re.sub(r'\\[a-zA-Z]+|\\text\{[^}]*\}', ' ', re.sub(r'\\text\{[^}]*\}', ' ', f)) for f in
                       formeln(t['text'] + t['resultat'] + t['loesung']))
    texvars = ' '.join(re.findall(r'(?<![a-zA-Z])[a-zA-Z]_\d|[a-zA-Z]', re.sub(r'([a-zA-Z])_(\d)', r' \1_\2 ', texvars)))
    envs = proben(t['pruefung'] + ' ' + texvars, bed)
    soll = [eval(t['pruefung'], dict(NAMEN), dict(env)) for env in envs]
    res, runden = formeln(t['resultat']), re.search(r'Dezimale|auf ganze', a['auftrag'] + t['text'])

    # 1. Resultat gegen pruefung
    zahl['resultate'] += 1
    kandidaten = {}
    aussage = re.match(r'(Richtig|Falsch)\b', t['resultat'])
    if aussage:
        if any(bool(s) != (aussage.group(1) == 'Richtig') for s in soll):
            melde(f'«{aussage.group(1)}» widerspricht der pruefung')
    for env, s in zip(envs, soll):
        i = 0
        for x in () if aussage else s if isinstance(s, tuple) else (s,):
            if x is None:
                i += 1
            elif isinstance(x, bool):
                if not x:
                    melde('Bedingung in pruefung nicht erfüllt')
            else:
                if i >= len(res):
                    melde(f'pruefung verlangt Zahl {i + 1}, das Resultat hat nur {len(res)} Formeln')
                    break
                glied = REL.split(res[i])
                m = re.fullmatch(r'\s*([a-zA-Z])\s*', glied[0])
                if len(glied) > 1 and glied[1] == '=' and m:
                    kandidaten.setdefault(m.group(1), [])
                    if x not in kandidaten[m.group(1)]:
                        kandidaten[m.group(1)].append(x)
                if a.get('logarithmisch'):
                    mant, ex = re.fullmatch(r'([\d.]+) \\cdot 10\^\{(\d+)\}', res[i]).groups()
                    if int(ex) != math.floor(x) or abs(10 ** (x - int(ex)) - float(mant)) > stellen(mant):
                        melde(f'Resultat {res[i]} passt nicht zu lg = {x}')
                else:
                    v = wert(glied[-1], env)
                    st = stellen(glied[-1]) if runden else None
                    if not (gleich(v, x) or (st and abs(v - x) <= st)):
                        melde(f'Resultat {glied[-1]} = {v}, pruefung = {x}')
                i += 1

    # 2. alle Gleichungen
    quellen = [('Resultat', t['resultat']), ('Lösung', t['loesung'])] + ([] if aussage else [('Aufgabe', t['text'])])
    unbekannt = [dict(zip(kandidaten, k)) for k in zip(*kandidaten.values())] if kandidaten and all(
        len(k) == len(next(iter(kandidaten.values()))) for k in kandidaten.values()) else [{}]
    # Hilfsgrössen des Lösungswegs (werte), bei einer Liste genügt einer der Werte
    liste = {k: v if isinstance(v, list) else [v] for k, v in t.get('werte', {}).items()}
    hilfen = [[{k: eval(w, dict(NAMEN), dict(env)) for k, w in zip(liste, wahl)} for env in envs]
              for wahl in itertools.product(*liste.values())]
    bekannt = set(kandidaten) | set(liste)
    for name, q in quellen:
        for f in formeln(q):
            for s in aussagen(f):
                try:
                    gut = any(all(kette_stimmt(s, {**env, **u, **h}) for env, h in zip(envs, hilf)) for u in unbekannt for hilf in hilfen)
                except OverflowError:                            # 7^500: nur über den Logarithmus geprüft
                    zahl['gross'] = zahl.get('gross', 0) + 1
                    continue
                except (Unlesbar, ValueError) as ex:
                    offen.append(f'{wo} {name}: {s.strip()}  ({ex})')
                    continue
                zahl['relationen'] += 1
                if not gut and not setzt(s, bekannt):
                    melde(f'{name}: {s.strip()} stimmt nicht')

    # 2b. Terme ohne Relationszeichen: der Term der Aufgabe und jede abgesetzte Zeile sind gleich gross wie die pruefung;
    #     eine Zeile, die mit = beginnt, setzt die vorige fort
    zahlen = [s[0] if isinstance(s, tuple) else s for s in soll]
    if not any(z is None or isinstance(z, bool) for z in zahlen) and a['stufe'] != 'anwendung' and not a.get('logarithmisch'):
        liste_soll = [x for x in soll[0] if x is not None and not isinstance(x, bool)] if isinstance(soll[0], tuple) else []
        erste = formeln(t['text'])[0]
        if len(formeln(t['text'])) == len(liste_soll) > 2:                                  # Zahlen ordnen: dieselben Zahlen in Aufgabe und Resultat
            if not all(map(gleich, sorted(liste_soll), sorted(wert(f, {}) for f in formeln(t['text'])))):
                melde('Aufgabe und pruefung enthalten nicht dieselben Zahlen')
            erste = '='
        zeilen = [erste] if not REL.search(erste) else []
        zeilen += [b for _, b in MATHE.findall(t['loesung']) if b and not REL.search(b)]
        for z in zeilen:
            zahl['terme'] = zahl.get('terme', 0) + 1
            if not all(gleich(wert(z, env), x) for env, x in zip(envs, zahlen)):
                melde(f'Term {z.strip()} hat nicht den Wert der pruefung')
    vorige = None
    for _, b in MATHE.findall(t['loesung']):
        if b and b.strip().startswith('=') and vorige:
            for env, h in zip(envs, hilfen[0]):
                letzt = REL.split(vorige)[-1]
                if not gleich(wert(letzt, {**env, **h}), wert(REL.split(b)[2], {**env, **h})):
                    melde(f'Zeile {b.strip()} passt nicht zur Zeile davor')
                    break
        vorige = b or vorige

    # Anklickbar ist eine Aufgabe nur, wenn alle Resultate Richtig/Falsch heissen: gemischt wäre ein Teil nicht anklickbar
    if aussage and any(x['resultat'] not in ('Richtig', 'Falsch') for x in a['teile']):
        melde('Richtig/Falsch gemischt mit anderen Resultaten')

    # 2c. Zuordnen: Resultat steht in der Auswahl, und bei Termen passt genau ein Eintrag
    if 'auswahl' in a:
        if t['resultat'] not in a['auswahl']:
            melde('Resultat steht nicht in der auswahl')
        if not any(isinstance(z, (bool, tuple)) for z in soll):
            passt = [w for w in a['auswahl'] if all(gleich(wert(formeln(w)[0], env), x) for env, x in zip(envs, soll))]
            if passt != [t['resultat']]:
                melde(f'auswahl: {len(passt)} Einträge passen')

    # 3. Rechnereingaben
    for ein, aus in re.findall(r'\[\[(.*?)\|(.*?)\]\]', t['loesung']):
        zahl['rechner'] += 1
        v = rechnereingabe(ein)
        if float(f'{v:.10g}') != float(aus):
            melde(f'Rechner {ein} zeigt {v:.10g}, nicht {aus}')
    if a['rechner'] is False and '[[' in t['loesung']:
        melde('Rechnereingabe in einer Aufgabe ohne Rechner')


def setzt(s, bekannt):
    """«u = 100» legt einen Wert fest (Gegenbeispiel, Angabe in der Aufgabe), solange u keine gesuchte Grösse ist."""
    m = re.fullmatch(r'\s*([a-zA-Z](?:_\d)?)\s*=\s*(?:-?[\d.\\,]+|\\frac\{\d+\}\{\d+\})\s*(?:\\text\{\w+\}|\\frac\{\\text\{km\}\}\{\\text\{s\}\})?\s*', s)
    return bool(m) and m.group(1) not in bekannt


def gegenprobe():
    """Jede Ziffer in den Formeln um 1 erhöhen: Merkt der Selbsttest es nicht, prüft er diese Stelle nicht."""
    for pfad in PFADE:
        for feld in ('resultat', 'loesung', 'text'):
            n, still = 0, []
            for a in importlib.import_module('lernpfad_' + pfad).AUFGABEN:
                for i, t in enumerate(a['teile']):
                    s = t[feld]
                    formel = [m.span() for m in re.finditer(r'\\\(.*?\\\)|\\\[.*?\\\]|\[\[.*?\]\]', s, re.S)]
                    for m in re.finditer(r'\d', s):
                        if not any(x <= m.start() < y for x, y in formel):
                            continue
                        n += 1
                        fehler.clear()
                        offen.clear()
                        verfaelscht = s[:m.start()] + str((int(m.group()) + 1) % 10) + s[m.end():]
                        try:
                            teil_pruefen(a, pfad, {**t, feld: verfaelscht})
                        except Exception:                        # nicht mehr auswertbar: ebenfalls gemerkt
                            continue
                        if not fehler and not offen:
                            still.append(f"{a['id']}{'abcdefghij'[i]}: …{s[max(0, m.start() - 22):m.start()]}>{m.group()}<{s[m.end():m.end() + 12]}…")
            print(f'{pfad} {feld}: {n} Ziffern verfälscht, {len(still)} nicht gemerkt', *still, sep='\n   ')
    return 0


def main(argv):
    if '--gegenprobe' in argv:
        return gegenprobe()
    for pfad in PFADE:
        aufgaben = importlib.import_module('lernpfad_' + pfad).AUFGABEN
        ids, ist = [a['id'] for a in aufgaben], {}
        if len(ids) != len(set(ids)):
            fehler.append(f'{pfad}: doppelte id')
        for a in aufgaben:
            wo = f"{pfad} {a['id']}"
            for feld in PFLICHT:
                if feld not in a:
                    fehler.append(f'{wo}: Feld {feld} fehlt')
            if a['stufe'] == 'kern' and not a.get('lernen'):
                fehler.append(f'{wo}: Kernaufgabe ohne lernen')
            if (a['stufe'] == 'anwendung') != ('niveau' in a):
                fehler.append(f'{wo}: niveau gehört zu Anwendungsaufgaben und nur dorthin')
            schluessel = (a['stufe'], '' if a['stufe'] == 'anwendung' else a['kompetenz'])
            ist[schluessel] = ist.get(schluessel, 0) + len(a['teile'])
            alles = a['titel'] + a['auftrag'] + ''.join(t['text'] + t['resultat'] + t['loesung'] for t in a['teile'])
            if 'ß' in alles or '$' in alles or re.search(r'\d,\d', alles):
                fehler.append(f'{wo}: ß, $ oder Dezimalkomma')
            for i, t in enumerate(a['teile']):
                try:
                    teil_pruefen(a, f"{wo}{'abcdefghij'[i]}", t)
                except Exception as ex:                          # ein kaputter Ausdruck soll die übrigen nicht verdecken
                    fehler.append(f"{wo}{'abcdefghij'[i]}: {type(ex).__name__} {ex}")
        for k, soll in UMFANG[pfad].items():
            n = ist.get(k, 0)
            if abs(n - soll) > max(1, 0.1 * soll):
                fehler.append(f'{pfad}: {" ".join(k)} hat {n} Teilaufgaben, Richtwert ist {soll}')
        mein = [o for o in offen if o.startswith(pfad)]
        if len(mein) > OFFEN_MAX[pfad]:
            fehler.append(f'{pfad}: {len(mein)} Ausdrücke nicht auswertbar, erlaubt sind {OFFEN_MAX[pfad]} (--offen zeigt sie)')
        print(f'Lernpfad {pfad}: {len(aufgaben)} Aufgaben, {sum(ist.values())} Teilaufgaben; {zahl}, nicht auswertbar {len(mein)}')
    if '--offen' in argv:
        print(*offen, sep='\n')
    if fehler:
        print('FEHLER:', *dict.fromkeys(fehler), sep='\n  ')
        return 1
    print('Alle Resultate, Lösungswege und Rechneranzeigen stimmen.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
