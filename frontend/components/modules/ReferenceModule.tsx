"use client";

import { useState } from "react";
import { searchReference, getShortcuts } from "@/lib/api";

export default function ReferenceModule() {
  const [query, setQuery] = useState("");
  const [result, setResult] = useState("");
  const [shortcuts, setShortcuts] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleSearch = async () => {
    if (!query.trim()) return;
    setLoading(true);
    try {
      const data = await searchReference(query);
      setResult(data.result);
    } catch {
      setResult("Error de conexión");
    } finally {
      setLoading(false);
    }
  };

  const handleLoadShortcuts = async () => {
    try {
      const data = await getShortcuts();
      setShortcuts(data.shortcuts);
    } catch {}
  };

  return (
    <div className="flex flex-col h-full overflow-hidden">
      <div className="p-4 bg-ableton-surface border-b border-ableton-border">
        <div className="flex gap-2">
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSearch()}
            placeholder="Busca atajos, workflows, tips... (ej: duplicar clips, exportar)"
            className="input-field flex-1"
          />
          <button onClick={handleSearch} disabled={loading} className="btn-primary">
            {loading ? "..." : "Buscar"}
          </button>
          <button onClick={handleLoadShortcuts} className="btn-secondary">
            📋 Atajos
          </button>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {result && (
          <div className="bg-ableton-surface border border-ableton-border rounded-lg p-4 text-sm whitespace-pre-wrap">
            {result}
          </div>
        )}

        {shortcuts && (
          <div className="space-y-4">
            {Object.entries(shortcuts).map(([cat, items]: [string, any]) => (
              <div key={cat}>
                <h3 className="text-sm font-medium text-ableton-accent mb-2 capitalize">{cat}</h3>
                <div className="grid grid-cols-1 gap-1">
                  {items.map((s: any, i: number) => (
                    <div key={i} className="flex items-center gap-3 py-1.5 px-3 bg-ableton-elevated rounded text-sm">
                      <kbd className="px-2 py-0.5 bg-ableton-bg border border-ableton-border rounded text-xs font-mono text-ableton-accent min-w-[120px] text-center">
                        {s.keys}
                      </kbd>
                      <span className="text-ableton-text">{s.action}</span>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}

        {!result && !shortcuts && (
          <div className="flex items-center justify-center h-full text-ableton-muted text-sm">
            Busca cualquier tema de Ableton Live 12 para obtener referencia rápida
          </div>
        )}
      </div>
    </div>
  );
}
