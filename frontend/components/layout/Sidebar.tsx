"use client";

import { useAppStore } from "@/lib/store";

const modules = [
  { id: "chat", label: "Chat AI", icon: "💬", desc: "Asistente general" },
  { id: "mixer", label: "Mezcla", icon: "🎛️", desc: "Mixer & Mastering" },
  { id: "composition", label: "Composición", icon: "🎹", desc: "Acordes & Melodías" },
  { id: "sound-design", label: "Sound Design", icon: "🔊", desc: "Síntesis & FX" },
  { id: "arrangement", label: "Arreglos", icon: "📐", desc: "Estructura del track" },
  { id: "midi-generator", label: "MIDI", icon: "🎵", desc: "Generar patrones" },
  { id: "audio-analysis", label: "Análisis", icon: "📊", desc: "Analizar audio" },
  { id: "troubleshoot", label: "Solucionar", icon: "🔧", desc: "Diagnosticar issues" },
  { id: "reference", label: "Referencia", icon: "📚", desc: "Shortcuts & Tips" },
];

export default function Sidebar() {
  const { activePanel, setActivePanel, sidebarOpen } = useAppStore();

  if (!sidebarOpen) return null;

  return (
    <aside className="w-56 bg-ableton-surface border-r border-ableton-border flex flex-col h-full">
      {/* Logo */}
      <div className="p-4 border-b border-ableton-border">
        <h1 className="text-lg font-bold text-ableton-accent">
          AbletonAI
        </h1>
        <p className="text-xs text-ableton-muted">Studio v1.0</p>
      </div>

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto py-2">
        {modules.map((mod) => (
          <button
            key={mod.id}
            onClick={() => setActivePanel(mod.id)}
            className={`w-full flex items-center gap-3 px-4 py-2.5 text-left transition-colors ${
              activePanel === mod.id
                ? "bg-ableton-accent bg-opacity-15 text-ableton-accent border-r-2 border-ableton-accent"
                : "text-ableton-text hover:bg-ableton-elevated"
            }`}
          >
            <span className="text-lg">{mod.icon}</span>
            <div>
              <div className="text-sm font-medium">{mod.label}</div>
              <div className="text-xs text-ableton-muted">{mod.desc}</div>
            </div>
          </button>
        ))}
      </nav>

      {/* Status footer */}
      <StatusFooter />
    </aside>
  );
}

function StatusFooter() {
  const { abletonConnected, aiAvailable } = useAppStore();

  return (
    <div className="p-3 border-t border-ableton-border space-y-1">
      <StatusDot connected={abletonConnected} label="Ableton Live" />
      <StatusDot connected={aiAvailable} label="Ollama AI" />
    </div>
  );
}

function StatusDot({ connected, label }: { connected: boolean; label: string }) {
  return (
    <div className="flex items-center gap-2 text-xs">
      <div
        className={`w-2 h-2 rounded-full ${
          connected ? "bg-ableton-success animate-pulse-slow" : "bg-ableton-danger"
        }`}
      />
      <span className={connected ? "text-ableton-text" : "text-ableton-muted"}>
        {label}
      </span>
    </div>
  );
}
