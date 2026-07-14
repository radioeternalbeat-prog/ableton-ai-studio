/**
 * API client for AbletonAI Studio backend.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface ChatResponse {
  response: string;
  context_used: string;
  ableton_connected: boolean;
}

export interface StatusResponse {
  server: string;
  ableton: { connected: boolean; host: string; port: number };
  ai: { provider: string; model: string; host: string };
  websocket_clients: number;
}

// Generic fetch wrapper
async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}

// Status
export const getStatus = () => apiFetch<StatusResponse>("/api/status");

// Chat
export const sendMessage = (messages: ChatMessage[], context = "general") =>
  apiFetch<ChatResponse>("/api/chat/message", {
    method: "POST",
    body: JSON.stringify({ messages, context, include_session: true }),
  });

// Mixer
export const getTracks = () => apiFetch<any>("/api/mixer/tracks");
export const setVolume = (track: number, volume: number) =>
  apiFetch<any>(`/api/mixer/volume?track_index=${track}&volume=${volume}`, { method: "POST" });
export const setPan = (track: number, pan: number) =>
  apiFetch<any>(`/api/mixer/pan?track_index=${track}&pan=${pan}`, { method: "POST" });
export const analyzeMix = (description: string, genre: string) =>
  apiFetch<any>("/api/mixer/analyze", {
    method: "POST",
    body: JSON.stringify({ description, genre }),
  });

// Composition
export const generateChords = (params: any) =>
  apiFetch<any>("/api/composition/chord-progression", { method: "POST", body: JSON.stringify(params) });
export const generateMelody = (params: any) =>
  apiFetch<any>("/api/composition/melody", { method: "POST", body: JSON.stringify(params) });
export const getGenrePresets = () => apiFetch<any>("/api/composition/genre-presets");

// Sound Design
export const designSound = (params: any) =>
  apiFetch<any>("/api/sound-design/design", { method: "POST", body: JSON.stringify(params) });
export const suggestEffectChain = (params: any) =>
  apiFetch<any>("/api/sound-design/effect-chain", { method: "POST", body: JSON.stringify(params) });

// Arrangement
export const generateArrangement = (params: any) =>
  apiFetch<any>("/api/arrangement/generate", { method: "POST", body: JSON.stringify(params) });
export const getArrangementTemplate = (genre: string) =>
  apiFetch<any>(`/api/arrangement/templates/${genre}`);

// MIDI
export const generateDrums = (params: any) =>
  apiFetch<any>("/api/midi/drums", { method: "POST", body: JSON.stringify(params) });
export const generateBass = (params: any) =>
  apiFetch<any>("/api/midi/bass", { method: "POST", body: JSON.stringify(params) });
export const sendToAbleton = (track: number, slot: number, notes: any[], length: number) =>
  apiFetch<any>("/api/midi/send-to-ableton", {
    method: "POST",
    body: JSON.stringify({ track_index: track, clip_slot: slot, notes, clip_length: length }),
  });

// Troubleshoot
export const diagnoseIssue = (params: any) =>
  apiFetch<any>("/api/troubleshoot/diagnose", { method: "POST", body: JSON.stringify(params) });

// Reference
export const searchReference = (query: string) =>
  apiFetch<any>("/api/reference/search", { method: "POST", body: JSON.stringify({ query }) });
export const getShortcuts = () => apiFetch<any>("/api/reference/shortcuts");

// WebSocket connection
export function createWSConnection(onMessage: (data: any) => void): WebSocket {
  const ws = new WebSocket(`ws://localhost:8000/api/chat/ws`);
  ws.onmessage = (event) => onMessage(JSON.parse(event.data));
  return ws;
}
