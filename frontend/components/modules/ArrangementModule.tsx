"use client";

import { useState } from "react";
import { generateArrangement, getArrangementTemplate } from "@/lib/api";

export default function ArrangementModule() {
  const [genre, setGenre] = useState("techno");
  const [tempo, setTempo] = useState(128);
  const [duration, setDuration] = useState(6);
  const [mood, setMood] = useState("dark");
  const [result, setResult] = useState("");
  const [template, setTemplate] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleGenerate = async () => {
    setLoading(true);
    try {
      const data = await generateArrangement({ genre, tempo, duration_minutes: duration, mood });
      setResult(data.arrangement);
    } catch {
      setResult("Error de conexión");
    } finally {
      setLoading(false);
    }
  };

  const handleLoadTemplate = async () => {
    try {
      const data = await getArrangementTemplate(genre);
      setTemplate(data);
    } catch {}
  };

  return (
    <div className="flex flex-col h-full overflow-hidden">
      <div className="p-4 bg-ableton-surface border-b border-ableton-border">
        <div className="grid grid-cols-5 gap-3">
          <div>
            <label className="text-xs text-ableton-muted">Género</label>
            <select value={genre} onChange={(e) => setGenre(e.target.value)} className="select-field w-full mt-1">
              <option value="techno">Techno</option>
              <option value="house">House</option>
              <option value="trance">Trance</option>
            </select>
          </div>
          <div>
            <label className="text-xs text-ableton-muted">BPM</label>
            <input type="number" value={tempo} onChange={(e) => setTempo(Number(e.target.value))} className="input-field mt-1" />
          </div>
          <div>
            <label className="text-xs text-ableton-muted">Duración (min)</label>
            <input type="number" value={duration} onChange={(e) => setDuration(Number(e.target.value))} className="input-field mt-1" />
          </div>
          <div>
            <label className="text-xs text-ableton-muted">Mood</label>
            <select value={mood} onChange={(e) => setMood(e.target.value)} className="select-field w-full mt-1">
              <option value="dark">Dark</option>
              <option value="euphoric">Euphoric</option>
              <option value="energetic">Energetic</option>
              <option value="hypnotic">Hypnotic</option>
            </select>
          </div>
          <div className="flex flex-col justify-end gap-1">
            <button onClick={handleGenerate} disabled={loading} className="btn-primary text-sm">
              {loading ? "..." : "Generar AI"}
            </button>
            <button onClick={handleLoadTemplate} className="btn-secondary text-sm">
              Template
            </button>
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {/* Template visualization */}
        {template?.sections && (
          <div>
            <h3 className="text-sm font-medium text-ableton-accent mb-2">
              📐 Template: {template.name}
            </h3>
            <div className="flex gap-0.5 h-12 mb-2">
              {template.sections.map((s: any, i: number) => (
                <div
                  key={i}
                  className="bg-ableton-elevated border border-ableton-border rounded-sm flex items-end justify-center relative group"
                  style={{ flex: s.bars }}
                  title={`${s.name}: ${s.bars} bars`}
                >
                  <div
                    className="w-full bg-ableton-accent rounded-sm opacity-60"
                    style={{ height: `${s.energy * 10}%` }}
                  />
                  <span className="absolute top-0.5 left-1 text-[8px] text-ableton-muted">
                    {s.name}
                  </span>
                </div>
              ))}
            </div>
            <div className="grid grid-cols-1 gap-1">
              {template.sections.map((s: any, i: number) => (
                <div key={i} className="flex items-center gap-3 text-xs py-1 border-b border-ableton-border">
                  <span className="w-20 font-medium text-ableton-accent">{s.name}</span>
                  <span className="w-12 text-ableton-muted">{s.bars} bars</span>
                  <div className="flex gap-0.5">
                    {Array.from({length: 10}).map((_, ei) => (
                      <div key={ei} className={`w-2 h-2 rounded-sm ${ei < s.energy ? "bg-ableton-meter" : "bg-ableton-bg"}`} />
                    ))}
                  </div>
                  <span className="flex-1 text-ableton-muted">{s.desc}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* AI Generated arrangement */}
        {result && (
          <div>
            <h3 className="text-sm font-medium text-ableton-accent3 mb-2">🤖 Arreglo Generado por AI:</h3>
            <div className="bg-ableton-surface border border-ableton-border rounded-lg p-4 text-sm whitespace-pre-wrap">
              {result}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
