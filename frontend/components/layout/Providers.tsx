"use client";

import { ToastProvider } from "@/components/ui/Toast";
import { ChatWidget } from "@/components/chat/ChatWidget";

export function Providers({ children }: { children: React.ReactNode }) {
  return (
    <ToastProvider>
      {children}
      <ChatWidget />
    </ToastProvider>
  );
}
