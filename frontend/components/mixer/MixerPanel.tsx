"use client";

import { useState, useEffect } from "react";
import { useAppStore } from "@/lib/store";
import { getTracks, setVolume, setPan, analyzeMix } from "@/lib/api";

export default function MixerPanel() {
  const { tracks, setTracks, abletonConnected } = useAppStore();
  const [analysisResult, setAnalysisResult] = useState("");
  const [description, setDescription] = useState("");
  const [genre, setGenre] = useState("techno");
  const [analyzing, setAnalyzing] = useState(false);

  useEffect(() => {
    if (abletonConnected) {
      loadTracks();
      const interval = setInterval(loadTracks, 2000);
      return () => clearInterval(interval);
    }
  }, [abletonConnected]);

  const loadTracks = async () => {
    try {
      const data = await getTracks();
      if (data.tracks) setTracks(data.tracks);
    } catch {}
  };

  const handleAnalyze = async () => {
    if (!description.trim()) return;
    setAnalyzing(true);
    try {
      const result = await analyzeMix(description, genre);
      setAnalysisResult(result.analysis);
    } catch {
      setAnalysisResult("Error al analizar la mezcla.");
    } finally {
      setAnalyzing(false);
    }
  };

  return (
    <div className="flex flex-col h-full overflow-hidden">
      {/* Mixer Faders */}
      <div className="flex-1 overflow-x-auto p-4">
        {!abletonConnected ? (
          <DisconnectedState />
        ) : tracks.length === 0 ? (
          <div className="flex items-center justify-center h-full text-ableton-muted">
            No hay tracks. Abre un proyecto en Ableton Live.
          </div>
        ) : (
          <div className="flex gap-1 h-full min-h-[300px]">
            {tracks.map((track: any) => (
              <TrackStrip
                key={track.index}
                track={track}
                onVolumeChange={(v) => setVolume(track.index, v)}
                onPanChange={(p) => setPan(track.index, p)}
              />
            ))}
          </div>
        )}
      </div>

      {/* AI Mix Analysis */}
      <div className="border-t border-ableton-border p-4 bg-ableton-surface">
        <h3 className="text-sm font-medium mb-2 text-ableton-accent3">
          🤖 Análisis AI de Mezcla
        </h3>
        <div className="flex gap-2 mb-2">
          <input
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Describe tu proyecto (ej: techno melódico con kick pesado)"
            className="input-field flex-1"
          />
          <select
            value={genre}
            onChange={(e) => setGenre(e.target.value)}
            className="select-field"
          >
            <option value="techno">Techno</option>
            <option value="house">House</option>
            <option value="trance">Trance</option>
            <option value="dnb">DnB</option>
            <option value="ambient">Ambient</option>
          </select>
          <button onClick={handleAnalyze} disabled={analyzing} className="btn-primary">
            {analyzing ? "..." : "Analizar"}
          </button>
        </div>
        {analysisResult && (
          <div className="mt-2 p-3 bg-ableton-bg rounded-lg max-h-48 overflow-y-auto text-sm whitespace-pre-wrap">
            {analysisResult}
          </div>
        )}
      </div>
    </div>
  );
}

function TrackStrip({
  track,
  onVolumeChange,
  onPanChange,
}: {
  track: any;
  onVolumeChange: (v: number) => void;
  onPanChange: (p: number) => void;
}) {
  const volume = track.volume ?? 0.85;
  const volumeDb = volume > 0 ? (20 * Math.log10(volume)).toFixed(1) : "-inf";

  return (
    <div className="flex flex-col items-center w-16 min-w-[64px] bg-ableton-elevated rounded-md p-2 gap-2">
      {/* Track name */}
      <div className="text-[10px] text-ableton-muted truncate w-full text-center">
        {track.name || `Track ${track.index + 1}`}
      </div>

      {/* Volume fader visual */}
      <div className="flex-1 w-2 bg-ableton-bg rounded-full relative min-h-[100px]">
        <div
          className="absolute bottom-0 w-full rounded-full bg-ableton-meter"
          style={{ height: `${volume * 100}%` }}
        />
      </div>

      {/* Volume dB */}
      <div className="text-[10px] font-mono text-ableton-muted">
        {volumeDb} dB
      </div>

      {/* Volume slider */}
      <input
        type="range"
        min="0"
        max="1"
        step="0.01"
        value={volume}
        onChange={(e) => onVolumeChange(parseFloat(e.target.value))}
        className="w-12 h-1 accent-ableton-accent"
      />

      {/* Track index */}
      <div className="text-[9px] text-ableton-border font-mono">
        {track.index + 1}
      </div>
    </div>
  );
}

function DisconnectedState() {
  return (
    <div className="flex flex-col items-center justify-center h-full text-center space-y-3">
      <div className="text-4xl">🔌</div>
      <h3 className="text-lg font-medium text-ableton-muted">
        Ableton Live no conectado
      </h3>
      <p className="text-sm text-ableton-muted max-w-md">
        Para usar el mixer en tiempo real, instala AbletonOSC y
        conecta Ableton Live 12. Lee la guía en la sección de documentación.
      </p>
    </div>
  );
}
