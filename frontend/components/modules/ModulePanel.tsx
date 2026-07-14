"use client";

import { useState } from "react";
import { useAppStore } from "@/lib/store";
import { sendMessage } from "@/lib/api";
import CompositionModule from "./CompositionModule";
import SoundDesignModule from "./SoundDesignModule";
import ArrangementModule from "./ArrangementModule";
import MIDIModule from "./MIDIModule";
import TroubleshootModule from "./TroubleshootModule";
import ReferenceModule from "./ReferenceModule";
import AudioAnalysisModule from "./AudioAnalysisModule";

interface ModulePanelProps {
  module: string;
}

export default function ModulePanel({ module }: ModulePanelProps) {
  switch (module) {
    case "composition":
      return <CompositionModule />;
    case "sound-design":
      return <SoundDesignModule />;
    case "arrangement":
      return <ArrangementModule />;
    case "midi-generator":
      return <MIDIModule />;
    case "troubleshoot":
      return <TroubleshootModule />;
    case "reference":
      return <ReferenceModule />;
    case "audio-analysis":
      return <AudioAnalysisModule />;
    default:
      return (
        <div className="flex items-center justify-center h-full text-ableton-muted">
          Módulo no encontrado
        </div>
      );
  }
}
