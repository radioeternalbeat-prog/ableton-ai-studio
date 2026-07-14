import type { Metadata } from "next";
import "@/styles/globals.css";

export const metadata: Metadata = {
  title: "AbletonAI Studio",
  description: "AI-powered music production assistant for Ableton Live 12",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="es">
      <body className="h-screen w-screen overflow-hidden">
        {children}
      </body>
    </html>
  );
}
