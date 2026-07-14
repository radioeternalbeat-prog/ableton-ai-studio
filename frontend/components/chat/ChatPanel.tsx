"use client";

import { useState, useRef, useEffect } from "react";
import { useAppStore } from "@/lib/store";
import { sendMessage, ChatMessage } from "@/lib/api";

export default function ChatPanel() {
  const { messages, addMessage, isLoading, setLoading, currentModule } = useAppStore();
  const [input, setInput] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(scrollToBottom, [messages]);

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMsg = input.trim();
    setInput("");
    addMessage({ role: "user", content: userMsg, module: currentModule });
    setLoading(true);

    try {
      const chatHistory: ChatMessage[] = [
        ...messages.slice(-10).map((m) => ({ role: m.role, content: m.content })),
        { role: "user" as const, content: userMsg },
      ];

      const response = await sendMessage(chatHistory, currentModule);
      addMessage({ role: "assistant", content: response.response, module: currentModule });
    } catch (error) {
      addMessage({
        role: "assistant",
        content: "⚠️ Error de conexión. Verifica que el backend esté ejecutándose en http://localhost:8000",
      });
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="flex flex-col h-full">
      {/* Messages area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && <WelcomeMessage />}

        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
          >
            <div
              className={`max-w-[80%] rounded-lg px-4 py-3 ${
                msg.role === "user"
                  ? "bg-ableton-accent bg-opacity-20 text-ableton-text"
                  : "bg-ableton-surface border border-ableton-border text-ableton-text"
              }`}
            >
              {msg.role === "assistant" && (
                <div className="flex items-center gap-1.5 mb-1.5">
                  <span className="text-xs">🤖</span>
                  <span className="text-xs text-ableton-accent3 font-medium">AbletonAI</span>
                </div>
              )}
              <div className="text-sm whitespace-pre-wrap leading-relaxed">
                {msg.content}
              </div>
            </div>
          </div>
        ))}

        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-ableton-surface border border-ableton-border rounded-lg px-4 py-3">
              <div className="flex items-center gap-2">
                <div className="flex gap-1">
                  <div className="w-2 h-2 bg-ableton-accent3 rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
                  <div className="w-2 h-2 bg-ableton-accent3 rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
                  <div className="w-2 h-2 bg-ableton-accent3 rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
                </div>
                <span className="text-xs text-ableton-muted">Pensando...</span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input area */}
      <div className="border-t border-ableton-border p-4">
        <div className="flex gap-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Pregunta sobre producción, mezcla, sound design..."
            className="input-field resize-none h-12 min-h-[48px] max-h-32"
            rows={1}
          />
          <button
            onClick={handleSend}
            disabled={isLoading || !input.trim()}
            className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed px-6"
          >
            Enviar
          </button>
        </div>
        <div className="flex items-center gap-2 mt-2">
          <QuickAction label="Sugerir EQ para kick" />
          <QuickAction label="Progresión para techno" />
          <QuickAction label="Cómo hacer sidechain" />
        </div>
      </div>
    </div>
  );
}

function QuickAction({ label }: { label: string }) {
  const { addMessage, setLoading } = useAppStore();

  const handleClick = async () => {
    addMessage({ role: "user", content: label });
    setLoading(true);
    try {
      const response = await sendMessage([{ role: "user", content: label }], "general");
      addMessage({ role: "assistant", content: response.response });
    } catch {
      addMessage({ role: "assistant", content: "⚠️ Error de conexión con el backend." });
    } finally {
      setLoading(false);
    }
  };

  return (
    <button
      onClick={handleClick}
      className="text-xs px-2 py-1 bg-ableton-elevated border border-ableton-border rounded hover:border-ableton-accent transition-colors text-ableton-muted hover:text-ableton-text"
    >
      {label}
    </button>
  );
}

function WelcomeMessage() {
  return (
    <div className="flex flex-col items-center justify-center h-full text-center space-y-4">
      <div className="text-6xl">🎹</div>
      <h2 className="text-2xl font-bold text-ableton-accent">AbletonAI Studio</h2>
      <p className="text-ableton-muted max-w-md">
        Tu asistente de producción musical con IA. Pregúntame sobre mezcla, composición,
        sound design, arreglos, o cualquier tema de producción electrónica en Ableton Live 12.
      </p>
      <div className="grid grid-cols-2 gap-2 mt-4 max-w-lg">
        {[
          "¿Cómo configurar sidechain en techno?",
          "Genera una progresión en Am para trance",
          "Diseña un bass patch con Operator",
          "Tips para mejorar mi mastering",
        ].map((q) => (
          <button
            key={q}
            className="text-left text-xs p-3 bg-ableton-surface border border-ableton-border rounded-lg hover:border-ableton-accent transition-colors"
          >
            {q}
          </button>
        ))}
      </div>
    </div>
  );
}
