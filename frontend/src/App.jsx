import { useEffect, useMemo, useState } from "react";
import { Library, Music2, Play, Plus, Save, Sparkles, Trash2 } from "lucide-react";
import {
  createProgression,
  deleteProgression,
  fetchProgressions,
  fetchTheory,
  updateProgression
} from "./api.js";
import {
  chordFrequencies,
  chordName,
  defaultChords,
  emptyProgression,
  keys,
  qualityLabels,
  romanName
} from "./theory.js";

const qualities = Object.keys(qualityLabels);

function payloadFor(progression) {
  return {
    title: progression.title,
    description: progression.description,
    key: progression.key,
    mode: progression.mode,
    tempo: Number(progression.tempo),
    timeSignature: progression.timeSignature,
    tags: progression.tags,
    isPublic: progression.isPublic,
    chords: progression.chords.map((chord, index) => ({
      position: index,
      degree: Number(chord.degree),
      accidental: chord.accidental || "",
      quality: chord.quality,
      inversion: Number(chord.inversion || 0),
      durationBeats: Number(chord.durationBeats || 4),
      lyricHint: chord.lyricHint || ""
    }))
  };
}

function App() {
  const [progressions, setProgressions] = useState([]);
  const [current, setCurrent] = useState(emptyProgression());
  const [selectedChord, setSelectedChord] = useState(0);
  const [theory, setTheory] = useState({ diatonicChords: [], progressionIdeas: [] });
  const [status, setStatus] = useState("Gotowe");
  const [isPlaying, setIsPlaying] = useState(false);

  useEffect(() => {
    fetchProgressions()
      .then((data) => {
        setProgressions(data.results);
        if (data.results.length) {
          setCurrent(data.results[0]);
        }
      })
      .catch(() => setStatus("Backend nie odpowiada. Edytor działa lokalnie."));
  }, []);

  useEffect(() => {
    fetchTheory(current.mode)
      .then(setTheory)
      .catch(() => {
        setTheory({
          diatonicChords: defaultChords(current.mode).map((chord) => ({
            degree: chord.degree,
            quality: chord.quality,
            roman: romanName(chord)
          })),
          progressionIdeas: []
        });
      });
  }, [current.mode]);

  const totalBeats = useMemo(
    () => current.chords.reduce((sum, chord) => sum + Number(chord.durationBeats || 0), 0),
    [current.chords]
  );

  const updateCurrent = (patch) => setCurrent((value) => ({ ...value, ...patch }));

  const updateChord = (index, patch) => {
    setCurrent((value) => ({
      ...value,
      chords: value.chords.map((chord, chordIndex) =>
        chordIndex === index ? { ...chord, ...patch } : chord
      )
    }));
  };

  const addChord = (degree = 1, quality = "maj") => {
    setCurrent((value) => ({
      ...value,
      chords: [
        ...value.chords,
        { degree, quality, durationBeats: 4, inversion: 0, accidental: "", lyricHint: "" }
      ]
    }));
    setSelectedChord(current.chords.length);
  };

  const removeChord = (index) => {
    if (current.chords.length === 1) {
      return;
    }
    setCurrent((value) => ({
      ...value,
      chords: value.chords.filter((_, chordIndex) => chordIndex !== index)
    }));
    setSelectedChord(Math.max(0, index - 1));
  };

  const applyCadence = (degrees) => {
    const diatonic = defaultChords(current.mode);
    updateCurrent({
      chords: degrees.map((degree) => ({
        ...diatonic[degree - 1],
        durationBeats: 4,
        inversion: 0,
        accidental: "",
        lyricHint: ""
      }))
    });
    setSelectedChord(0);
  };

  const save = async () => {
    try {
      setStatus("Zapisywanie...");
      const saved = current.id
        ? await updateProgression(current.id, payloadFor(current))
        : await createProgression(payloadFor(current));
      setCurrent(saved);
      setProgressions((items) => {
        const exists = items.some((item) => item.id === saved.id);
        return exists ? items.map((item) => (item.id === saved.id ? saved : item)) : [saved, ...items];
      });
      setStatus("Zapisano w bazie");
    } catch (error) {
      setStatus(`Nie zapisano: ${error.message}`);
    }
  };

  const removeProgression = async () => {
    if (!current.id) {
      setCurrent(emptyProgression());
      return;
    }
    try {
      await deleteProgression(current.id);
      const remaining = progressions.filter((item) => item.id !== current.id);
      setProgressions(remaining);
      setCurrent(remaining[0] || emptyProgression());
      setStatus("Usunięto progresję");
    } catch (error) {
      setStatus(`Nie usunięto: ${error.message}`);
    }
  };

  const play = async () => {
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    if (!AudioContext || isPlaying) {
      return;
    }

    const context = new AudioContext();
    const master = context.createGain();
    master.gain.setValueAtTime(0.08, context.currentTime);
    master.connect(context.destination);

    let cursor = context.currentTime + 0.08;
    const secondsPerBeat = 60 / Number(current.tempo || 96);
    setIsPlaying(true);

    current.chords.forEach((chord) => {
      const duration = Math.max(0.2, Number(chord.durationBeats || 4) * secondsPerBeat);
      chordFrequencies(chord, current.key, current.mode).forEach((frequency) => {
        const oscillator = context.createOscillator();
        const envelope = context.createGain();
        oscillator.type = "triangle";
        oscillator.frequency.value = frequency;
        envelope.gain.setValueAtTime(0, cursor);
        envelope.gain.linearRampToValueAtTime(0.9, cursor + 0.03);
        envelope.gain.exponentialRampToValueAtTime(0.001, cursor + duration - 0.02);
        oscillator.connect(envelope).connect(master);
        oscillator.start(cursor);
        oscillator.stop(cursor + duration);
      });
      cursor += duration;
    });

    window.setTimeout(() => {
      setIsPlaying(false);
      context.close();
    }, Math.ceil((cursor - context.currentTime) * 1000));
  };

  const activeChord = current.chords[selectedChord] || current.chords[0];

  return (
    <div className="app-shell">
      <aside className="library-panel">
        <div className="brand">
          <div className="brand-mark">
            <Music2 size={22} />
          </div>
          <div>
            <h1>ChordLab</h1>
            <p>Progresje i harmonia</p>
          </div>
        </div>

        <button className="primary-action" onClick={() => setCurrent(emptyProgression())}>
          <Plus size={18} />
          Nowa progresja
        </button>

        <div className="section-heading">
          <Library size={16} />
          Biblioteka
        </div>

        <div className="progression-list">
          {progressions.map((progression) => (
            <button
              key={progression.id}
              className={`progression-row ${progression.id === current.id ? "active" : ""}`}
              onClick={() => {
                setCurrent(progression);
                setSelectedChord(0);
              }}
            >
              <span>{progression.title}</span>
              <small>
                {progression.key} {progression.mode} · {progression.chords.length} ak.
              </small>
            </button>
          ))}
          {!progressions.length && <p className="muted">Brak zapisanych progresji.</p>}
        </div>
      </aside>

      <main className="workspace">
        <header className="topbar">
          <div className="title-stack">
            <input
              className="title-input"
              value={current.title}
              onChange={(event) => updateCurrent({ title: event.target.value })}
              aria-label="Tytuł progresji"
            />
            <input
              className="description-input"
              value={current.description}
              onChange={(event) => updateCurrent({ description: event.target.value })}
              placeholder="Opis sekcji, nastroju albo refrenu"
              aria-label="Opis progresji"
            />
          </div>
          <div className="toolbar">
            <button className="icon-button" onClick={play} title="Odtwórz progresję">
              <Play size={18} />
              <span>{isPlaying ? "Gra..." : "Play"}</span>
            </button>
            <button className="icon-button" onClick={save} title="Zapisz w bazie danych">
              <Save size={18} />
              <span>Zapisz</span>
            </button>
            <button className="icon-button danger" onClick={removeProgression} title="Usuń progresję">
              <Trash2 size={18} />
            </button>
          </div>
        </header>

        <section className="controls-strip">
          <label>
            Tonacja
            <select value={current.key} onChange={(event) => updateCurrent({ key: event.target.value })}>
              {keys.map((key) => (
                <option key={key}>{key}</option>
              ))}
            </select>
          </label>
          <label>
            Tryb
            <div className="segmented">
              {["major", "minor"].map((mode) => (
                <button
                  key={mode}
                  className={current.mode === mode ? "selected" : ""}
                  onClick={() => updateCurrent({ mode })}
                >
                  {mode === "major" ? "Major" : "Minor"}
                </button>
              ))}
            </div>
          </label>
          <label>
            Tempo
            <input
              type="number"
              min="40"
              max="240"
              value={current.tempo}
              onChange={(event) => updateCurrent({ tempo: event.target.value })}
            />
          </label>
          <label>
            Metrum
            <select
              value={current.timeSignature}
              onChange={(event) => updateCurrent({ timeSignature: event.target.value })}
            >
              <option>4/4</option>
              <option>3/4</option>
              <option>6/8</option>
            </select>
          </label>
          <div className="status-pill">{status}</div>
        </section>

        <section className="timeline">
          {current.chords.map((chord, index) => (
            <button
              key={`${index}-${chord.degree}-${chord.quality}`}
              className={`chord-tile ${selectedChord === index ? "selected" : ""}`}
              onClick={() => setSelectedChord(index)}
            >
              <strong>{chordName(chord, current.key, current.mode)}</strong>
              <span>{romanName(chord)}</span>
              <small>{chord.durationBeats} beat</small>
            </button>
          ))}
          <button className="add-tile" onClick={() => addChord()} title="Dodaj akord">
            <Plus size={22} />
          </button>
        </section>

        <section className="editor-grid">
          <div className="editor-panel">
            <div className="panel-title">Edytor akordu</div>
            <div className="chord-editor">
              <label>
                Stopień
                <select
                  value={activeChord.degree}
                  onChange={(event) => updateChord(selectedChord, { degree: Number(event.target.value) })}
                >
                  {[1, 2, 3, 4, 5, 6, 7].map((degree) => (
                    <option key={degree} value={degree}>
                      {degree}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Alteracja
                <select
                  value={activeChord.accidental}
                  onChange={(event) => updateChord(selectedChord, { accidental: event.target.value })}
                >
                  <option value="">Natural</option>
                  <option value="b">Flat</option>
                  <option value="#">Sharp</option>
                </select>
              </label>
              <label>
                Jakość
                <select
                  value={activeChord.quality}
                  onChange={(event) => updateChord(selectedChord, { quality: event.target.value })}
                >
                  {qualities.map((quality) => (
                    <option key={quality} value={quality}>
                      {qualityLabels[quality]}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Długość
                <input
                  type="number"
                  min="0.5"
                  max="16"
                  step="0.5"
                  value={activeChord.durationBeats}
                  onChange={(event) => updateChord(selectedChord, { durationBeats: event.target.value })}
                />
              </label>
              <label>
                Inwersja
                <input
                  type="number"
                  min="0"
                  max="3"
                  value={activeChord.inversion}
                  onChange={(event) => updateChord(selectedChord, { inversion: event.target.value })}
                />
              </label>
              <button className="outline-action" onClick={() => removeChord(selectedChord)}>
                <Trash2 size={16} />
                Usuń akord
              </button>
            </div>

            <div className="degree-palette">
              {theory.diatonicChords.map((chord) => (
                <button key={chord.degree} onClick={() => addChord(chord.degree, chord.quality)}>
                  <strong>{chord.roman}</strong>
                  <span>{qualityLabels[chord.quality]}</span>
                </button>
              ))}
            </div>
          </div>

          <aside className="analysis-panel">
            <div className="panel-title">
              <Sparkles size={16} />
              Analiza
            </div>
            <div className="metric-row">
              <span>Akordy</span>
              <strong>{current.chords.length}</strong>
            </div>
            <div className="metric-row">
              <span>Długość</span>
              <strong>{totalBeats} beat</strong>
            </div>
            <div className="metric-row">
              <span>Funkcje</span>
              <strong>{current.chords.map(romanName).join(" - ")}</strong>
            </div>

            <div className="idea-list">
              {theory.progressionIdeas.map((idea) => (
                <button key={idea.name} onClick={() => applyCadence(idea.degrees)}>
                  <strong>{idea.name}</strong>
                  <span>{idea.description}</span>
                </button>
              ))}
            </div>
          </aside>
        </section>
      </main>
    </div>
  );
}

export default App;
