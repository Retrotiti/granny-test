"""The tune of the game, written for it: "La berceuse de Mamie", in A minor, three beats in a bar, 16 bars.
It climbs a fifth and falls back on the note beside (Eb: the interval that sounds wrong), and its last bar stays on G#:
the last note, the A that would finish it, is always missing. Mamie only sings it when she keeps you (film `garde` of film.js).
Used by music.py (menu, attic, search, chase) and fredon.py (Mamie hums)."""
# bar, beat, length in beats, note
A1 = [(0, 0, 2, 'A4'), (0, 2, 1, 'E5'), (1, 0, 2, 'Eb5'), (1, 2, 1, 'C5'), (2, 0, 1, 'B4'), (2, 1, 1, 'C5'), (2, 2, 1, 'A4'), (3, 0, 3, 'G#4')]
A2 = [(4, 0, 2, 'A4'), (4, 2, 1, 'F5'), (5, 0, 2, 'E5'), (5, 2, 1, 'Eb5'), (6, 0, 1, 'B4'), (6, 1, 1, 'C5'), (6, 2, 1, 'G#4'), (7, 0, 3, 'A4')]
B = [(8, 0, 1, 'C5'), (8, 1, 1, 'D5'), (8, 2, 1, 'Eb5'), (9, 0, 2, 'D5'), (9, 2, 1, 'A4'), (10, 0, 1, 'Bb4'), (10, 1, 1, 'D5'), (10, 2, 1, 'C5'), (11, 0, 3, 'Bb4')]
A3 = [(12, 0, 2, 'A4'), (12, 2, 1, 'E5'), (13, 0, 2, 'Eb5'), (13, 2, 1, 'C5'), (14, 0, 1, 'B4'), (14, 1, 1, 'C5'), (14, 2, 1, 'A4'), (15, 0, 3, 'G#4')]
TUNE = A1 + A2 + B + A3
CHORDS = ['A3 E4 C5', 'A3 Eb4 C5', 'A3 E4 A4', 'E3 B4 D5', 'D4 F4 A4', 'A3 E4 C5', 'E3 G#4 D5', 'A3 E4 C5', 'C4 Eb4 G4', 'D4 F4 A4', 'Bb3 D4 F4', 'Bb3 D4 E4', 'A3 E4 C5', 'A3 Eb4 C5', 'D4 F4 B4', 'E3 B4 D5']
