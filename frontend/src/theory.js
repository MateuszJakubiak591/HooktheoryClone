export const keys = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"];

const semitoneMap = {
  C: 0,
  Db: 1,
  D: 2,
  Eb: 3,
  E: 4,
  F: 5,
  Gb: 6,
  G: 7,
  Ab: 8,
  A: 9,
  Bb: 10,
  B: 11
};

const noteNames = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"];
const majorScale = [0, 2, 4, 5, 7, 9, 11];
const minorScale = [0, 2, 3, 5, 7, 8, 10];

const roman = {
  maj: ["I", "II", "III", "IV", "V", "VI", "VII"],
  min: ["i", "ii", "iii", "iv", "v", "vi", "vii"],
  dim: ["i°", "ii°", "iii°", "iv°", "v°", "vi°", "vii°"],
  aug: ["I+", "II+", "III+", "IV+", "V+", "VI+", "VII+"]
};

export const qualityLabels = {
  maj: "Major",
  min: "Minor",
  dim: "Dim",
  aug: "Aug",
  sus2: "Sus2",
  sus4: "Sus4",
  maj7: "Maj7",
  min7: "Min7",
  dom7: "7"
};

export function defaultChords(mode = "major") {
  const qualities = mode === "minor"
    ? ["min", "dim", "maj", "min", "min", "maj", "maj"]
    : ["maj", "min", "min", "maj", "maj", "min", "dim"];

  return qualities.map((quality, index) => ({
    degree: index + 1,
    quality,
    durationBeats: 4,
    inversion: 0,
    accidental: "",
    lyricHint: ""
  }));
}

export function chordName(chord, key, mode) {
  const scale = mode === "minor" ? minorScale : majorScale;
  const root = semitoneMap[key] ?? 0;
  const accidentalOffset = chord.accidental === "#" ? 1 : chord.accidental === "b" ? -1 : 0;
  const note = noteNames[(root + scale[chord.degree - 1] + accidentalOffset + 12) % 12];
  const suffix = {
    maj: "",
    min: "m",
    dim: "dim",
    aug: "aug",
    sus2: "sus2",
    sus4: "sus4",
    maj7: "maj7",
    min7: "m7",
    dom7: "7"
  }[chord.quality] || "";
  return `${note}${suffix}`;
}

export function romanName(chord) {
  const baseQuality = chord.quality === "min7" ? "min" : chord.quality === "dim" ? "dim" : chord.quality === "aug" ? "aug" : "maj";
  const suffix = chord.quality === "maj7" ? "maj7" : chord.quality === "min7" || chord.quality === "dom7" ? "7" : chord.quality === "sus2" || chord.quality === "sus4" ? chord.quality : "";
  return `${chord.accidental || ""}${roman[baseQuality][chord.degree - 1]}${suffix}`;
}

export function chordFrequencies(chord, key, mode) {
  const scale = mode === "minor" ? minorScale : majorScale;
  const rootMidi = 48 + (semitoneMap[key] ?? 0) + scale[chord.degree - 1] + (chord.accidental === "#" ? 1 : chord.accidental === "b" ? -1 : 0);
  const intervals = {
    maj: [0, 4, 7],
    min: [0, 3, 7],
    dim: [0, 3, 6],
    aug: [0, 4, 8],
    sus2: [0, 2, 7],
    sus4: [0, 5, 7],
    maj7: [0, 4, 7, 11],
    min7: [0, 3, 7, 10],
    dom7: [0, 4, 7, 10]
  }[chord.quality] || [0, 4, 7];

  return intervals.map((interval) => {
    const midi = rootMidi + interval + 12;
    return 440 * Math.pow(2, (midi - 69) / 12);
  });
}

export function emptyProgression() {
  return {
    title: "Nowa progresja",
    description: "",
    key: "C",
    mode: "major",
    tempo: 96,
    timeSignature: "4/4",
    tags: ["draft"],
    isPublic: true,
    chords: [
      { degree: 1, quality: "maj", durationBeats: 4, inversion: 0, accidental: "", lyricHint: "" },
      { degree: 5, quality: "maj", durationBeats: 4, inversion: 0, accidental: "", lyricHint: "" },
      { degree: 6, quality: "min", durationBeats: 4, inversion: 0, accidental: "", lyricHint: "" },
      { degree: 4, quality: "maj", durationBeats: 4, inversion: 0, accidental: "", lyricHint: "" }
    ]
  };
}
