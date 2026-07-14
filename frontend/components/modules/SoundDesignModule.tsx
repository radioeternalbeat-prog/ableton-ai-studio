"use client";

import { useState } from "react";
import { designSound, suggestEffectChain } from "@/lib/api";

export default function SoundDesignModule() {
  const [soundType, setSoundType] = useState("bass");
  const [genre, setGenre] = useState("techno");
  const [character, setCharacter] = useState("");
  const [synth, setSynth] = useState("");
  const [result, setResult] = useState("");
  const [loading, setLoading] = useState(false);
  const [tab, setTab] = useState<"design" | "chain">("design");

  const handleDesign = async () => {
    setLoading(true);
    try {
      if (tab === "design") {
        const data = await designSound({
          sound_type: soundType,
          genre,
          character,
          synth_preference: synth,
        });
        setResult(data.recipe);
      } else {
        const data = await suggestEffectChain({
          sound_type: soundType,
          genre,
          goal: character,
        });
        setResult(data.chain);
      }
    } catch {
      setResult("Error de conexión con el backend");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full overflow-hidden">
      <div className="p-4 bg-ableton-surface border-b border-ableton-border">
        <div className="flex gap-2 mb-4">
          <button
            onClick={() => setTab("design")}
            className={`px-3 py-1.5 text-sm rounded ${tab === "design" ? "bg-ableton-accent text-white" : "bg-ableton-elevated text-ableton-muted"}`}
          >
            🔊 Diseño de Sonido
          </button>
          <button
            onClick={() => setTab("chain")}
            className={`px-3 py-1.5 text-sm rounded ${tab === "chain" ? "bg-ableton-accent text-white" : "bg-ableton-elevated text-ableton-muted"}`}
          >
            ⛓️ Cadena de Efectos
          </button>
        </div>

        <div className="grid grid-cols-4 gap-3">
          <div>
            <label className="text-xs text-ableton-muted">Tipo de Sonido</label>
            <select value={soundType} onChange={(e) => setSoundType(e.target.value)} className="select-field w-full mt-1">
              <option value="bass">Bass</option>
              <option value="lead">Lead</option>
              <option value="pad">Pad</option>
              <option value="pluck">Pluck</option>
              <option value="fx">FX / Riser</option>
              <option value="kick">Kick</option>
            </select>
          </div>
          <div>
            <label className="text-xs text-ableton-muted">Género</label>
            <select value={genre} onChange={(e) => setGenre(e.target.value)} className="select-field w-full mt-1">
              <option value="techno">Techno</option>
              <option value="house">House</option>
              <option value="trance">Trance</option>
              <option value="dnb">DnB</option>
              <option value="ambient">Ambient</option>
            </select>
          </div>
          <div>
            <label className="text-xs text-ableton-muted">
              {tab === "design" ? "Carácter" : "Objetivo"}
            </label>
            <input
              value={character}
              onChange={(e) => setCharacter(e.target.value)}
              placeholder={tab === "design" ? "ej: agresivo, warm" : "ej: más ancho, más punch"}
              className="input-field mt-1"
            />
          </div>
          <div>
            <label className="text-xs text-ableton-muted">Sintetizador</label>
            <select value={synth} onChange={(e) => setSynth(e.target.value)} className="select-field w-full mt-1">
              <option value="">Auto (mejor opción)</option>
              <option value="operator">Operator</option>
              <option value="wavetable">Wavetable</option>
              <option value="analog">Analog</option>
              <option value="drift">Drift</option>
            </select>
          </div>
        </div>

        <button onClick={handleDesign} disabled={loading} className="btn-primary mt-3 w-full">
          {loading ? "Generando receta..." : tab === "design" ? "Diseñar Sonido" : "Sugerir Cadena"}
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-4">
        {result ? (
          <div className="bg-ableton-surface border border-ableton-border rounded-lg p-4">
            <div className="text-sm whitespace-pre-wrap leading-relaxed">{result}</div>
          </div>
        ) : (
          <div className="flex items-center justify-center h-full text-ableton-muted text-sm">
            Selecciona parámetros y obtén recetas completas de sound design
          </div>
        )}
      </div>
    </div>
  );
}
