#!/usr/bin/env python3
"""Gegenrechnung zu den Reglerstellungen der Exponenten-Leiter und der Faktor-Kette (Prüfung 25.12.2026, H2/M1).

    node scripts/lp/potenzen-wurzeln/pruefe_roh.mjs 50 /pfad/regler.json
    python3 scripts/lp/potenzen-wurzeln/pruefe_leiter.py /pfad/regler.json

Leiter: Für jede der 8 × 17 × 6 Stellungen wird B^(m/n) exakt (Fraction, ganzzahlige Wurzel) bzw. mit 50 Stellen
(Decimal) gerechnet und mit der Anzeige verglichen: Hinter «=» muss der exakte Wert stehen, hinter «≈» ein Wert mit
mindestens drei geltenden Ziffern, der richtig gerundet ist. Das Bild zeigt denselben Wert wie der Formelkasten.
Kette: x^n exakt (Zehntel als Bruch) gegen die Anzeige, Treffer nur bei Gleichheit mit dem Ziel."""
import json, re, sys
from decimal import Decimal, getcontext
from fractions import Fraction
from math import gcd
getcontext().prec = 60
BASEN = [8, 8, 16, 16, 27, 32, 64, 100]
ZIEL = ['64', '125', '64', '256', '243', '0.008', '20']
HOCH = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻', '0123456789-')


def wurzel(B, n):
    r = round(B ** (1 / n))
    for k in (r - 1, r, r + 1):
        if k ** n == B:
            return k
    return None


def zahl(t):
    """Anzeige → (Fraction | Decimal, Zahl der geltenden Ziffern)."""
    t = t.replace('\u202f', '').replace('−', '-').strip()
    m = re.fullmatch(r'([\d.]+) · 10\^?(-?\d+)', t)
    if m:
        return Decimal(m.group(1)) * Decimal(10) ** int(m.group(2)), len(m.group(1).replace('.', ''))
    m = re.fullmatch(r'10\^(-?\d+)', t)
    if m:
        return Fraction(10) ** int(m.group(1)), 99
    m = re.fullmatch(r'1/(\d+)', t)
    if m:
        return Fraction(1, int(m.group(1))), 99
    return Decimal(t), len(t.replace('.', '').lstrip('0'))


def lies(html):
    """Letztes Glied der Formelzeile: ('=' | '≈', Text); Hochstellung als ^."""
    s = re.sub(r'<sup[^>]*>(.*?)</sup>', r'^\1', html)
    s = re.sub(r'<[^>]+>', '', s).replace('&lt;', '<').replace('&gt;', '>')
    i = max(s.rfind('='), s.rfind('≈'))
    return s[i], s[i + 1:].strip(), s


fehler, n_ex, n_ca = [], 0, 0
d = json.load(open(sys.argv[1]))
assert len(d['leiter']) == 8 * 17 * 6, len(d['leiter'])
for r in d['leiter']:
    B, m, n = BASEN[r['aufgabe'] - 1], int(r['m']), int(r['n'])
    g = gcd(abs(m), n); mk, nk = m // g, n // g
    w = wurzel(B, nk)
    art, text, ganz = lies(r['formel'])
    wo = f"Basis {B}, m = {m}, n = {n}: «{ganz}»"
    try:
        v, ziff = zahl(text)
    except Exception as e:
        fehler.append(wo + f' — nicht lesbar ({e})'); continue
    if r['bild'] is not None:
        bild = re.sub(r'[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+', lambda h: '^' + h.group(0).translate(HOCH), r['bild']).replace('−', '-')
        bt = (('≈ ' if art == '≈' else '') + text).replace('−', '-')
        if bild.replace(' ', '') != bt.replace(' ', ''):
            fehler.append(wo + f" — Bild zeigt «{r['bild']}»")
    if w is not None:
        exakt = Fraction(w) ** mk
        if art == '=':
            n_ex += 1
            if Fraction(v) != exakt:
                fehler.append(wo + f' — exakt wäre {exakt}')
        else:
            n_ca += 1
            if exakt.denominator < 10**9 and exakt.numerator < 10**9:
                fehler.append(wo + ' — exakter Wert nur genähert gezeigt')
            wahr = Decimal(exakt.numerator) / Decimal(exakt.denominator)
            if ziff < 3 or abs(Decimal(v) - wahr) > abs(wahr) * Decimal(5) / Decimal(10) ** ziff:
                fehler.append(wo + f' — wahr {wahr:.6E}')
    else:
        n_ca += 1
        wahr = (Decimal(B).ln() * Decimal(mk) / Decimal(nk)).exp()
        if art != '≈':
            fehler.append(wo + ' — irrationaler Wert hinter «=»')
        # richtig gerundet: Abweichung höchstens eine halbe Einheit der letzten gezeigten Stelle
        if ziff < 3:
            fehler.append(wo + f' — nur {ziff} geltende Ziffer(n), wahr {wahr:.6E}')
        halb = Decimal(10) ** (wahr.adjusted() - ziff + 1) * Decimal('0.5000001')
        if abs(Decimal(v) - wahr) > halb * 10 or (ziff <= 4 and abs(Decimal(v) - wahr) > halb * Decimal('1.0001') and Decimal(v).adjusted() == wahr.adjusted()):
            fehler.append(wo + f' — wahr {wahr:.8E}')

n_k = 0
for r in d['kette']:
    x, n, A = Fraction(str(r['x'])), int(r['n']), Fraction(ZIEL[r['aufgabe'] - 1])
    v = x ** n
    s = re.sub(r'<sup[^>]*>(.*?)</sup>', r'^\1', r['formel']); s = re.sub(r'<[^>]+>', '', s).replace('&lt;', '<').replace('&gt;', '>').replace('\u202f', '')
    m = re.fullmatch(r'([\d.]+)\^(\d) = ([\d.]+)(?: ([<>]) ([\d.]+))?', s.strip())
    n_k += 1
    if not m:
        fehler.append(f'Kette x = {x}, n = {n}: «{s}» nicht lesbar'); continue
    gezeigt = Fraction(m.group(3))
    if abs(gezeigt - v) > Fraction(1, 10**6) / 2 + Fraction(1, 10**12):
        fehler.append(f'Kette x = {x}, n = {n}: «{s}», wahr {float(v)}')
    if m.group(4) is None:
        if v != A:
            fehler.append(f'Kette x = {x}, n = {n}: als Treffer gezeigt, aber {float(v)} ≠ {float(A)}')
    elif (v < A) != (m.group(4) == '<') or v == A or Fraction(m.group(5)) != A:
        fehler.append(f'Kette x = {x}, n = {n}: Vergleich falsch in «{s}»')

for f in fehler[:40]:
    print('  ✗', f)
print(f'Leiter: {n_ex} exakte, {n_ca} genäherte Anzeigen · Kette: {n_k} Stellungen')
print('ALLE REGLERSTELLUNGEN STIMMEN' if not fehler else f'{len(fehler)} ABWEICHUNGEN')
sys.exit(1 if fehler else 0)
