"""Compose la boucle 8 bits originale de La Tour de Cendre (musique.wav)."""
import random, wave

FREQ, CROCHE = 22050, 0.2
NOTES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11, "G#": 8}


def hz(note, octave):
    return 440 * 2 ** ((NOTES[note] + (octave - 4) * 12 - 9) / 12)


# une mesure = 8 croches ; "-" prolonge, "." silence
MELODIE = """A4 - C5 - E5 - D5 C5 | B4 - G4 - D5 - B4 - | C5 - A4 - F5 - E5 D5 | E5 - - - G#4 - B4 -
A4 C5 E5 - A5 - G5 E5 | D5 - B4 G4 D5 - F5 - | E5 - C5 A4 D5 - B4 G#4 | A4 - - - - - . .
F5 - E5 - D5 - A4 - | E5 - D5 - C5 - G4 - | D5 - C5 - B4 - F4 - | E4 - G#4 - B4 - E5 -"""
ACCORDS = "Am G F E Am G E Am Dm C Bdim E".split()
ARPEGES = {"Am": "A C E", "G": "G B D", "F": "F A C", "E": "E G# B", "Dm": "D F A",
           "C": "C E G", "Bdim": "B D F"}


def carre(f, t, rapport):
    return 1.0 if (f * t) % 1 < rapport else -1.0


mesures = [m.split() for m in MELODIE.replace("\n", "|").split("|")]
assert len(mesures) == len(ACCORDS) and all(len(m) == 8 for m in mesures)
pas = int(FREQ * CROCHE)
piste = [0.0] * (pas * 8 * len(mesures))


def jouer(debut, longueur, f, volume, forme):
    for i in range(longueur):
        t = i / FREQ
        attaque = min(1, i / 80, (longueur - i) / 200)
        piste[debut + i] += volume * attaque * forme(f, t)


random.seed(8)
for m, (notes, accord) in enumerate(zip(mesures, ACCORDS)):
    base = m * 8 * pas
    i = 0
    while i < 8:
        duree = 1
        while i + duree < 8 and notes[i + duree] == "-":
            duree += 1
        if notes[i] not in ("-", "."):
            n, o = notes[i][:-1], int(notes[i][-1])
            jouer(base + i * pas, duree * pas, hz(n, o), 0.26, lambda f, t: carre(f, t, 0.25))
        i += duree
    ton = ARPEGES[accord].split()
    for i in range(16):  # arpege en doubles croches
        jouer(base + i * pas // 2, pas // 2, hz(ton[i % 3], 4), 0.08,
              lambda f, t: carre(f, t, 0.5))
    for i in range(4):  # basse triangle
        jouer(base + i * 2 * pas, 2 * pas, hz(ton[0 if i % 2 == 0 else 2], 2), 0.32,
              lambda f, t: 4 * abs((f * t) % 1 - 0.5) - 1)
    for i in range(1, 8, 2):  # percussion de bruit
        jouer(base + i * pas, 900, 0, 0.1, lambda f, t: random.uniform(-1, 1) * (1 - t * 24))

crete = max(map(abs, piste))
with wave.open("musique.wav", "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(1)
    w.setframerate(FREQ)
    w.writeframes(bytes(int(128 + 110 * x / crete) for x in piste))
print(len(piste) / FREQ, "secondes")
