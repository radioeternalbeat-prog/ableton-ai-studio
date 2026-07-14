/**
 * Global state management using Zustand.
 * Manages app state, chat history, Ableton connection, and UI state.
 */
import { create } from "zustand";

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: number;
  module?: string;
}

interface AppState {
  // Connection
  abletonConnected: boolean;
  aiAvailable: boolean;
  setAbletonConnected: (v: boolean) => void;
  setAiAvailable: (v: boolean) => void;

  // Chat
  messages: Message[];
  isLoading: boolean;
  currentModule: string;
  addMessage: (msg: Omit<Message, "id" | "timestamp">) => void;
  setLoading: (v: boolean) => void;
  setModule: (m: string) => void;
  clearMessages: () => void;

  // Mixer
  tracks: any[];
  setTracks: (t: any[]) => void;

  // UI
  sidebarOpen: boolean;
  toggleSidebar: () => void;
  activePanel: string;
  setActivePanel: (p: string) => void;
}

export const useAppStore = create<AppState>((set) => ({
  // Connection
  abletonConnected: false,
  aiAvailable: false,
  setAbletonConnected: (v) => set({ abletonConnected: v }),
  setAiAvailable: (v) => set({ aiAvailable: v }),

  // Chat
  messages: [],
  isLoading: false,
  currentModule: "general",
  addMessage: (msg) =>
    set((state) => ({
      messages: [
        ...state.messages,
        { ...msg, id: crypto.randomUUID(), timestamp: Date.now() },
      ],
    })),
  setLoading: (v) => set({ isLoading: v }),
  setModule: (m) => set({ currentModule: m }),
  clearMessages: () => set({ messages: [] }),

  // Mixer
  tracks: [],
  setTracks: (t) => set({ tracks: t }),

  // UI
  sidebarOpen: true,
  toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
  activePanel: "chat",
  setActivePanel: (p) => set({ activePanel: p }),
}));
