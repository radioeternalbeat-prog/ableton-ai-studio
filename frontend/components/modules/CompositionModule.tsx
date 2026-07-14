"use client";

import { useState } from "react";
import { generateChords, generateMelody } from "@/lib/api";

export default function CompositionModule() {
  const [key, setKey] = useState("Am");
  const [scale, setScale] = useState("natural_minor");
  const [genre, setGenre] = useState("techno");
  const [mood, setMood] = useState("dark");
  const [bars, setBars] = useState(8);
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [tab, setTab] = useState<"chords" | "melody">("chords");

  const handleGenerate = async () => {
    setLoading(true);
    try {
      if (tab === "chords") {
        const data = await generateChords({ key, scale, genre, mood, length_bars: bars });
        setResult(data);
      } else {
        const data = await generateMelody({ key, scale, genre, type: "lead", length_bars: bars });
        setResult(data);
      }
    } catch {
      setResult({ error: "Error de conexión con el backend" });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full overflow-hidden">
      {/* Controls */}
      <div className="p-4 bg-ableton-surface border-b border-ableton-border">
        {/* Tabs */}
        <div className="flex gap-2 mb-4">
          <button
            onClick={() => setTab("chords")}
            className={`px-3 py-1.5 text-sm rounded ${tab === "chords" ? "bg-ableton-accent text-white" : "bg-ableton-elevated text-ableton-muted"}`}
          >
            🎹 Progresiones
          </button>
          <button
            onClick={() => setTab("melody")}
            className={`px-3 py-1.5 text-sm rounded ${tab === "melody" ? "bg-ableton-accent text-white" : "bg-ableton-elevated text-ableton-muted"}`}
          >
            🎵 Melodías
          </button>
        </div>

        <div className="grid grid-cols-5 gap-3">
          <div>
            <label className="text-xs text-ableton-muted">Key</label>
            <select value={key} onChange={(e) => setKey(e.target.value)} className="select-field w-full mt-1">
              {["Am", "Cm", "Dm", "Em", "Fm", "Gm", "Bm", "C", "D", "E", "F", "G", "A", "B"].map(k => (
                <option key={k} value={k}>{k}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="text-xs text-ableton-muted">Escala</label>
            <select value={scale} onChange={(e) => setScale(e.target.value)} className="select-field w-full mt-1">
              <option value="natural_minor">Natural Minor</option>
              <option value="harmonic_minor">Harmonic Minor</option>
              <option value="dorian">Dorian</option>
              <option value="phrygian">Phrygian</option>
              <option value="lydian">Lydian</option>
              <option value="mixolydian">Mixolydian</option>
            </select>
          </div>
          <div>
            <label className="text-xs text-ableton-muted">Género</label>
            <select value={genre} onChange={(e) => setGenre(e.target.value)} className="select-field w-full mt-1">
              <option value="techno">Techno</option>
              <option value="house">House</option>
              <option value="trance">Trance</option>
              <option value="drum_and_bass">DnB</option>
              <option value="ambient">Ambient</option>
            </select>
          </div>
          <div>
            <label className="text-xs text-ableton-muted">Mood</label>
            <select value={mood} onChange={(e) => setMood(e.target.value)} className="select-field w-full mt-1">
              <option value="dark">Dark</option>
              <option value="euphoric">Euphoric</option>
              <option value="hypnotic">Hypnotic</option>
              <option value="driving">Driving</option>
              <option value="dreamy">Dreamy</option>
            </select>
          </div>
          <div>
            <label className="text-xs text-ableton-muted">Bars</label>
            <select value={bars} onChange={(e) => setBars(Number(e.target.value))} className="select-field w-full mt-1">
              <option value={4}>4</option>
              <option value={8}>8</option>
              <option value={16}>16</option>
            </select>
          </div>
        </div>

        <button onClick={handleGenerate} disabled={loading} className="btn-primary mt-3 w-full">
          {loading ? "Generando..." : `Generar ${tab === "chords" ? "Progresión" : "Melodía"}`}
        </button>
      </div>

      {/* Result */}
      <div className="flex-1 overflow-y-auto p-4">
        {result && !result.error && (
          <div className="space-y-4">
            {/* Chord display */}
            {result.progression && (
              <div>
                <h3 className="text-sm font-medium text-ableton-accent2 mb-2">Progresión generada:</h3>
                <div className="flex flex-wrap gap-2 mb-4">
                  {result.progression.chords?.map((chord: any, i: number) => (
                    <div key={i} className="bg-ableton-elevated border border-ableton-border rounded-lg p-3 text-center min-w-[80px]">
                      <div className="text-lg font-bold text-ableton-accent2">{chord.name}</div>
                      <div className="text-xs text-ableton-muted">{chord.roman}</div>
                      <div className="text-[10px] text-ableton-muted mt-1">
                        {chord.notes?.map((n: any) => n.note_name).join(" ")}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* AI Advice */}
            {result.ai_advice && (
              <div>
                <h3 className="text-sm font-medium text-ableton-accent3 mb-2">🤖 Consejo AI:</h3>
                <div className="bg-ableton-surface border border-ableton-border rounded-lg p-4 text-sm whitespace-pre-wrap max-h-64 overflow-y-auto">
                  {result.ai_advice}
                </div>
              </div>
            )}
          </div>
        )}

        {result?.error && (
          <div className="text-ableton-danger text-sm">{result.error}</div>
        )}

        {!result && (
          <div className="flex items-center justify-center h-full text-ableton-muted text-sm">
            Configura los parámetros y genera una progresión o melodía
          </div>
        )}
      </div>
    </div>
  );
}
