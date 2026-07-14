"use client";

import { useAppStore } from "@/lib/store";

export default function Header() {
  const { activePanel, abletonConnected, toggleSidebar, currentModule, setModule } = useAppStore();

  const moduleNames: Record<string, string> = {
    chat: "Chat AI - Asistente General",
    mixer: "Mezcla & Mastering",
    composition: "Composición - Acordes & Melodías",
    "sound-design": "Sound Design - Síntesis & Efectos",
    arrangement: "Arreglos - Estructura del Track",
    "midi-generator": "Generador MIDI - Patrones",
    "audio-analysis": "Análisis de Audio",
    troubleshoot: "Troubleshooting - Diagnóstico",
    reference: "Referencia Rápida",
  };

  return (
    <header className="h-12 bg-ableton-elevated border-b border-ableton-border flex items-center justify-between px-4">
      <div className="flex items-center gap-3">
        <button
          onClick={toggleSidebar}
          className="text-ableton-muted hover:text-ableton-text transition-colors"
          title="Toggle sidebar"
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <line x1="3" y1="6" x2="21" y2="6" />
            <line x1="3" y1="12" x2="21" y2="12" />
            <line x1="3" y1="18" x2="21" y2="18" />
          </svg>
        </button>
        <h2 className="text-sm font-medium">{moduleNames[activePanel] || "AbletonAI Studio"}</h2>
      </div>

      <div className="flex items-center gap-4">
        {/* Connection badge */}
        <div className={`flex items-center gap-1.5 px-2 py-1 rounded text-xs ${
          abletonConnected
            ? "bg-ableton-success bg-opacity-15 text-ableton-success"
            : "bg-ableton-danger bg-opacity-15 text-ableton-danger"
        }`}>
          <div className={`w-1.5 h-1.5 rounded-full ${
            abletonConnected ? "bg-ableton-success" : "bg-ableton-danger"
          }`} />
          {abletonConnected ? "Ableton Conectado" : "Ableton Desconectado"}
        </div>

        {/* AI Model badge */}
        <div className="flex items-center gap-1.5 px-2 py-1 rounded text-xs bg-ableton-accent3 bg-opacity-15 text-ableton-accent3">
          <span>🤖</span> Mistral (Local)
        </div>
      </div>
    </header>
  );
}
