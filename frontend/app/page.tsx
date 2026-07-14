"use client";

import { useEffect } from "react";
import { useAppStore } from "@/lib/store";
import { getStatus } from "@/lib/api";
import Sidebar from "@/components/layout/Sidebar";
import Header from "@/components/layout/Header";
import ChatPanel from "@/components/chat/ChatPanel";
import MixerPanel from "@/components/mixer/MixerPanel";
import ModulePanel from "@/components/modules/ModulePanel";

export default function Home() {
  const {
    setAbletonConnected,
    setAiAvailable,
    activePanel,
    sidebarOpen,
  } = useAppStore();

  useEffect(() => {
    // Check server status on mount
    const checkStatus = async () => {
      try {
        const status = await getStatus();
        setAbletonConnected(status.ableton.connected);
        setAiAvailable(status.server === "online");
      } catch {
        setAbletonConnected(false);
        setAiAvailable(false);
      }
    };

    checkStatus();
    const interval = setInterval(checkStatus, 5000);
    return () => clearInterval(interval);
  }, [setAbletonConnected, setAiAvailable]);

  return (
    <div className="flex h-screen w-screen">
      {/* Sidebar Navigation */}
      <Sidebar />

      {/* Main Content */}
      <div className="flex flex-col flex-1 min-w-0">
        <Header />

        <main className="flex-1 flex overflow-hidden">
          {/* Main Panel */}
          <div className="flex-1 overflow-hidden">
            {activePanel === "chat" && <ChatPanel />}
            {activePanel === "mixer" && <MixerPanel />}
            {activePanel !== "chat" && activePanel !== "mixer" && (
              <ModulePanel module={activePanel} />
            )}
          </div>
        </main>
      </div>
    </div>
  );
}
