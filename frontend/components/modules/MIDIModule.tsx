"use client";

import { useState } from "react";
import { generateDrums, generateBass, sendToAbleton } from "@/lib/api";
import { useAppStore } from "@/lib/store";

export default function MIDIModule() {
  const { abletonConnected } = useAppStore();
  const [tab, setTab] = useState<"drums" | "bass">("drums");
  const [genre, setGenre] = useState("techno");
  const [variation, setVariation] = useState("standard");
  const [key, setKey] = useState("A");
  const [bassType, setBassType] = useState("sub");
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [trackIdx, setTrackIdx] = useState(0);
  const [clipSlot, setClipSlot] = useState(0);

  const handleGenerate = async () => {
    setLoading(true);
    try {
      if (tab === "drums") {
        const data = await generateDrums({ genre, variation, swing: 0.0, length_bars: 2 });
        setResult(data);
      } else {
        const data = await generateBass({ key, scale: "natural_minor", genre, type: bassType, length_bars: 2 });
        setResult(data);
      }
    } catch {
      setResult({ error: "Error de conexión" });
    } finally {
      setLoading(false);
    }
  };

  const handleSendToAbleton = async () => {
    if (!result?.pattern?.notes) return;
    try {
      await sendToAbleton(trackIdx, clipSlot, result.pattern.notes, result.pattern.clip_length_beats);
      alert("✅ Patrón enviado a Ableton!");
    } catch {
      alert("❌ Error al enviar a Ableton");
    }
  };

  return (
    <div className="flex flex-col h-full overflow-hidden">
      <div className="p-4 bg-ableton-surface border-b border-ableton-border">
        <div className="flex gap-2 mb-4">
          <button onClick={() => setTab("drums")} className={`px-3 py-1.5 text-sm rounded ${tab === "drums" ? "bg-ableton-accent2 text-white" : "bg-ableton-elevated text-ableton-muted"}`}>
            🥁 Drums
          </button>
          <button onClick={() => setTab("bass")} className={`px-3 py-1.5 text-sm rounded ${tab === "bass" ? "bg-ableton-accent2 text-white" : "bg-ableton-elevated text-ableton-muted"}`}>
            🎸 Bass
          </button>
        </div>

        <div className="grid grid-cols-4 gap-3">
          <div>
            <label className="text-xs text-ableton-muted">Género</label>
            <select value={genre} onChange={(e) => setGenre(e.target.value)} className="select-field w-full mt-1">
              <option value="techno">Techno</option>
              <option value="house">House</option>
              <option value="trance">Trance</option>
              <option value="drum_and_bass">DnB</option>
            </select>
          </div>

          {tab === "drums" ? (
            <div>
              <label className="text-xs text-ableton-muted">Variación</label>
              <select value={variation} onChange={(e) => setVariation(e.target.value)} className="select-field w-full mt-1">
                <option value="standard">Standard</option>
                <option value="minimal">Minimal</option>
                <option value="hard">Hard</option>
              </select>
            </div>
          ) : (
            <>
              <div>
                <label className="text-xs text-ableton-muted">Key</label>
                <select value={key} onChange={(e) => setKey(e.target.value)} className="select-field w-full mt-1">
                  {["A", "B", "C", "D", "E", "F", "G"].map(k => <option key={k} value={k}>{k}</option>)}
                </select>
              </div>
              <div>
                <label className="text-xs text-ableton-muted">Tipo</label>
                <select value={bassType} onChange={(e) => setBassType(e.target.value)} className="select-field w-full mt-1">
                  <option value="sub">Sub</option>
                  <option value="acid">Acid</option>
                  <option value="rolling">Rolling</option>
                  <option value="offbeat">Offbeat</option>
                </select>
              </div>
            </>
          )}

          <div className="flex items-end">
            <button onClick={handleGenerate} disabled={loading} className="btn-primary w-full">
              {loading ? "..." : "Generar"}
            </button>
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4">
        {result?.pattern && (
          <div className="space-y-4">
            {/* Pattern visualization */}
            <div>
              <h3 className="text-sm font-medium text-ableton-accent2 mb-2">
                Patrón generado ({result.pattern.notes.length} notas, {result.pattern.clip_length_beats} beats)
              </h3>
              <PatternGrid notes={result.pattern.notes} clipLength={result.pattern.clip_length_beats} />
            </div>

            {/* Send to Ableton */}
            {abletonConnected && (
              <div className="bg-ableton-elevated border border-ableton-border rounded-lg p-3">
                <h4 className="text-xs font-medium text-ableton-accent mb-2">Enviar a Ableton</h4>
                <div className="flex gap-2 items-end">
                  <div>
                    <label className="text-[10px] text-ableton-muted">Track</label>
                    <input type="number" min={0} value={trackIdx} onChange={(e) => setTrackIdx(Number(e.target.value))} className="input-field w-16 mt-0.5 text-sm" />
                  </div>
                  <div>
                    <label className="text-[10px] text-ableton-muted">Clip Slot</label>
                    <input type="number" min={0} value={clipSlot} onChange={(e) => setClipSlot(Number(e.target.value))} className="input-field w-16 mt-0.5 text-sm" />
                  </div>
                  <button onClick={handleSendToAbleton} className="btn-primary text-sm">
                    Enviar →
                  </button>
                </div>
              </div>
            )}
          </div>
        )}

        {result?.error && <div className="text-ableton-danger text-sm">{result.error}</div>}
      </div>
    </div>
  );
}

function PatternGrid({ notes, clipLength }: { notes: any[]; clipLength: number }) {
  const steps = Math.round(clipLength * 4); // 16th note grid

  return (
    <div className="bg-ableton-bg border border-ableton-border rounded p-2 overflow-x-auto">
      <div className="grid gap-px" style={{ gridTemplateColumns: `repeat(${steps}, 1fr)`, minWidth: `${steps * 20}px` }}>
        {/* Beat markers */}
        {Array.from({ length: steps }).map((_, i) => (
          <div key={`marker-${i}`} className={`h-4 text-center text-[8px] ${i % 4 === 0 ? "text-ableton-muted border-l border-ableton-border" : "text-transparent"}`}>
            {i % 4 === 0 ? Math.floor(i / 4) + 1 : ""}
          </div>
        ))}

        {/* Note grid - simplified visualization */}
        {Array.from({ length: steps }).map((_, i) => {
          const stepTime = i * 0.25;
          const hasNote = notes.some((n: any) => Math.abs(n.start_time - stepTime) < 0.12);
          return (
            <div
              key={`step-${i}`}
              className={`h-6 rounded-sm ${hasNote ? "bg-ableton-accent2" : "bg-ableton-elevated"} ${i % 4 === 0 ? "border-l border-ableton-border" : ""}`}
            />
          );
        })}
      </div>
    </div>
  );
}
