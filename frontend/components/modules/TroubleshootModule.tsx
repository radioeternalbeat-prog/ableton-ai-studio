"use client";

import { useState } from "react";
import { diagnoseIssue } from "@/lib/api";

export default function TroubleshootModule() {
  const [issueType, setIssueType] = useState("cpu");
  const [description, setDescription] = useState("");
  const [result, setResult] = useState("");
  const [loading, setLoading] = useState(false);

  const handleDiagnose = async () => {
    if (!description.trim()) return;
    setLoading(true);
    try {
      const data = await diagnoseIssue({
        issue_type: issueType,
        description,
        severity: "medium",
      });
      setResult(data.diagnosis);
    } catch {
      setResult("Error de conexión con el backend");
    } finally {
      setLoading(false);
    }
  };

  const quickIssues = [
    { type: "cpu", desc: "Mi CPU está al 100% y hay dropouts" },
    { type: "latency", desc: "Mucha latencia al grabar MIDI" },
    { type: "audio", desc: "Se escuchan clicks y pops" },
    { type: "midi", desc: "Mi controlador MIDI no responde" },
  ];

  return (
    <div className="flex flex-col h-full overflow-hidden">
      <div className="p-4 bg-ableton-surface border-b border-ableton-border">
        <div className="grid grid-cols-3 gap-3 mb-3">
          <div>
            <label className="text-xs text-ableton-muted">Tipo de Problema</label>
            <select value={issueType} onChange={(e) => setIssueType(e.target.value)} className="select-field w-full mt-1">
              <option value="cpu">CPU / Performance</option>
              <option value="audio">Audio (clicks, pops)</option>
              <option value="midi">MIDI</option>
              <option value="latency">Latencia</option>
              <option value="routing">Routing</option>
              <option value="plugin">Plugins</option>
              <option value="other">Otro</option>
            </select>
          </div>
          <div className="col-span-2">
            <label className="text-xs text-ableton-muted">Describe el problema</label>
            <input
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleDiagnose()}
              placeholder="Describe lo que está pasando..."
              className="input-field mt-1"
            />
          </div>
        </div>

        <div className="flex gap-2 items-center">
          <button onClick={handleDiagnose} disabled={loading || !description.trim()} className="btn-primary">
            {loading ? "Diagnosticando..." : "🔧 Diagnosticar"}
          </button>
          <span className="text-xs text-ableton-muted">Problemas comunes:</span>
          {quickIssues.map((qi) => (
            <button
              key={qi.type}
              onClick={() => { setIssueType(qi.type); setDescription(qi.desc); }}
              className="text-[10px] px-2 py-1 bg-ableton-elevated border border-ableton-border rounded hover:border-ableton-accent transition-colors"
            >
              {qi.desc}
            </button>
          ))}
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4">
        {result ? (
          <div className="bg-ableton-surface border border-ableton-border rounded-lg p-4 text-sm whitespace-pre-wrap leading-relaxed">
            {result}
          </div>
        ) : (
          <div className="flex items-center justify-center h-full text-ableton-muted text-sm">
            Describe tu problema y obtén un diagnóstico con soluciones paso a paso
          </div>
        )}
      </div>
    </div>
  );
}
