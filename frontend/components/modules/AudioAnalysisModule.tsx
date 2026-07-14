"use client";

import { useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function AudioAnalysisModule() {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append("file", file);

      const res = await fetch(`${API_BASE}/api/audio-analysis/analyze-file`, {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      setResult(data);
    } catch {
      setResult({ error: "Error al analizar el archivo" });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full overflow-hidden">
      <div className="p-4 bg-ableton-surface border-b border-ableton-border">
        <h3 className="text-sm font-medium mb-3">Analizar Audio de Referencia</h3>
        <div className="flex gap-3 items-end">
          <div className="flex-1">
            <label className="text-xs text-ableton-muted">Archivo de audio (.wav, .mp3)</label>
            <input
              type="file"
              accept="audio/*"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="mt-1 block w-full text-sm text-ableton-muted file:mr-4 file:py-2 file:px-4 file:rounded file:border-0 file:text-sm file:font-medium file:bg-ableton-accent file:text-white hover:file:bg-opacity-80"
            />
          </div>
          <button onClick={handleUpload} disabled={!file || loading} className="btn-primary">
            {loading ? "Analizando..." : "📊 Analizar"}
          </button>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4">
        {result?.analysis && (
          <div className="space-y-4">
            {/* Metrics Grid */}
            <div className="grid grid-cols-4 gap-3">
              <MetricCard label="BPM" value={result.analysis.bpm} unit="BPM" color="accent" />
              <MetricCard label="Key" value={result.analysis.key} unit="" color="accent2" />
              <MetricCard label="Loudness" value={result.analysis.estimated_loudness_lufs} unit="LUFS" color="accent3" />
              <MetricCard label="Peak" value={result.analysis.peak_db} unit="dB" color="warning" />
            </div>

            <div className="grid grid-cols-3 gap-3">
              <MetricCard label="Duración" value={result.analysis.duration_seconds} unit="seg" color="muted" />
              <MetricCard label="Spectral Centroid" value={result.analysis.spectral_centroid_hz} unit="Hz" color="muted" />
              <MetricCard label="Dynamic Range" value={result.analysis.dynamic_range_db} unit="dB" color="muted" />
            </div>

            {/* AI Insights */}
            {result.ai_insights && (
              <div>
                <h3 className="text-sm font-medium text-ableton-accent3 mb-2">🤖 Insights AI:</h3>
                <div className="bg-ableton-surface border border-ableton-border rounded-lg p-4 text-sm whitespace-pre-wrap">
                  {result.ai_insights}
                </div>
              </div>
            )}
          </div>
        )}

        {result?.error && (
          <div className="text-ableton-danger text-sm p-4">{result.error}</div>
        )}

        {!result && (
          <div className="flex items-center justify-center h-full text-ableton-muted text-sm">
            Sube un track de referencia para obtener análisis completo (BPM, Key, Loudness, etc.)
          </div>
        )}
      </div>
    </div>
  );
}

function MetricCard({ label, value, unit, color }: { label: string; value: any; unit: string; color: string }) {
  const colorClass = `text-ableton-${color}`;
  return (
    <div className="bg-ableton-elevated border border-ableton-border rounded-lg p-3 text-center">
      <div className="text-[10px] text-ableton-muted uppercase tracking-wide">{label}</div>
      <div className={`text-xl font-bold ${colorClass} mt-1`}>{value}</div>
      <div className="text-[10px] text-ableton-muted">{unit}</div>
    </div>
  );
}
