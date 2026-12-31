"""Zuordnung der Kompetenzmatrix (kompetenzen.html), getrennt nach Grundlagenfach und Schwerpunktfach.

Gepflegt werden die Dateien kompetenzen_g<Lerngebiet>.py (Grundlagenfach) und kompetenzen_s<Lerngebiet>.py
(Schwerpunktfach). Der Wortlaut der RLP-Kompetenzen steht nicht darin: scripts/build-kompetenzen.py liest
ihn aus dem Block .rlp-kompetenzen der Themenseite. Je Kompetenz, in der Reihenfolge des Blocks, stehen
hier das Material und die drei Stufen dieses Hauses.

Links sind (Text, Ziel). Ziele relativ zum Root, mit Anker; jeder Anker wird geprueft.
  lernen         dict mit praesentation, leitprogramm, clips, themenseite; praesentation=None: es gibt keine
  uebergang      was zum Ueben dient, bis es den Lernpfad gibt
  lernpfad       (freiwillig) Liste von Links in die Spalte «Ueben», ersetzt dort «Lernpfad folgt» und den uebergang
  automatisieren Liste von Links (Trainer, Zufallsuebungen der Leitprogramme)
  verknuepfen    Liste von Links (Animationen, Simulationen, Anwendungen in anderen Themen)
  verbindet      (freiwillig) weitere Kompetenz, die Stufe 3 braucht: [('s3.1-4', 'Extremwertaufgaben')]
Stufen: (Ich kann …, Aufgabe, Loesung) fuer 1 Verstehen, 2 Anwenden, 3 Uebertragen.
Traegt die Kompetenz den Vermerk «auch ohne Hilfsmittel», sind alle Aufgaben von Hand loesbar.
Der Lehrplan kennt keine Stufen: keine Aufgabe heisst «Ziel des Lehrplans» oder «weiterfuehrend».
Zahlen vor dem Eintragen mit python3 nachrechnen; Aufgaben nicht aus Leitprogramm, Gesamttest oder Themenseite.
Liegt ein Teilgebiet auf mehreren Themenseiten (2.2a bis c), steht jede Kompetenz nur EINMAL in der Matrix:
`seite` nennt die Seite, von der der Wortlaut kommt, die uebrigen stehen unter lernen/themenseite.
"""

# (Kuerzel, Name, [(Lerngebiet, Datendateien kompetenzen_<…>.py)])
FAECHER = [
    ('g', 'Grundlagenfach', [
        ('Arithmetik/Algebra', ['g1']), ('Gleichungen, Ungleichungen und Gleichungssysteme', ['g2']), ('Funktionen', ['g3']),
        ('Datenanalyse', ['g4']), ('Geometrie', ['g5'])]),
    ('s', 'Schwerpunktfach', [
        ('Arithmetik/Algebra', ['s1']), ('Gleichungen', ['s2']), ('Funktionen', ['s3']),
        ('Geometrie', ['s4a', 's4b'])]),
]
