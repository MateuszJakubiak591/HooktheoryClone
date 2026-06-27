MAJOR_PATTERN = [
    (1, "maj"),
    (2, "min"),
    (3, "min"),
    (4, "maj"),
    (5, "maj"),
    (6, "min"),
    (7, "dim"),
]

MINOR_PATTERN = [
    (1, "min"),
    (2, "dim"),
    (3, "maj"),
    (4, "min"),
    (5, "min"),
    (6, "maj"),
    (7, "maj"),
]

POPULAR_CADENCES = {
    "major": [
        [1, 5, 6, 4],
        [6, 4, 1, 5],
        [1, 6, 4, 5],
        [2, 5, 1],
        [1, 4, 5, 1],
    ],
    "minor": [
        [1, 6, 3, 7],
        [1, 4, 7, 3],
        [6, 7, 1, 1],
        [1, 7, 6, 7],
        [4, 7, 3, 6],
    ],
}

ROMAN = {
    ("maj", 1): "I",
    ("maj", 2): "II",
    ("maj", 3): "III",
    ("maj", 4): "IV",
    ("maj", 5): "V",
    ("maj", 6): "VI",
    ("maj", 7): "VII",
    ("min", 1): "i",
    ("min", 2): "ii",
    ("min", 3): "iii",
    ("min", 4): "iv",
    ("min", 5): "v",
    ("min", 6): "vi",
    ("min", 7): "vii",
    ("dim", 1): "i°",
    ("dim", 2): "ii°",
    ("dim", 3): "iii°",
    ("dim", 4): "iv°",
    ("dim", 5): "v°",
    ("dim", 6): "vi°",
    ("dim", 7): "vii°",
}


def diatonic_chords(mode):
    pattern = MINOR_PATTERN if mode == "minor" else MAJOR_PATTERN
    return [{"degree": degree, "quality": quality, "roman": roman_for(degree, quality)} for degree, quality in pattern]


def roman_for(degree, quality, accidental=""):
    base_quality = "maj" if quality in {"maj7", "dom7", "sus2", "sus4", "aug"} else "min" if quality == "min7" else quality
    suffix = ""
    if quality == "maj7":
        suffix = "maj7"
    elif quality == "min7":
        suffix = "7"
    elif quality == "dom7":
        suffix = "7"
    elif quality == "aug":
        suffix = "+"
    elif quality in {"sus2", "sus4"}:
        suffix = quality
    return f"{accidental}{ROMAN.get((base_quality, degree), str(degree))}{suffix}"


def suggestions_for(mode):
    return [
        {
            "name": " - ".join(str(degree) for degree in cadence),
            "degrees": cadence,
            "description": cadence_description(cadence),
        }
        for cadence in POPULAR_CADENCES.get(mode, POPULAR_CADENCES["major"])
    ]


def cadence_description(cadence):
    if cadence[-2:] == [5, 1]:
        return "Strong dominant-to-tonic resolution."
    if 6 in cadence and 4 in cadence:
        return "Pop-friendly loop with a stable lift before resolution."
    if cadence[0] == 1 and cadence[-1] == 1:
        return "Closed phrase that starts and ends at home."
    return "Reusable color pattern for sketching a section."
