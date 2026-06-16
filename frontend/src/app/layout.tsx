import type { Metadata } from "next";
import { AuthProvider } from "@/context/AuthContext";
import NavBar from "@/components/NavBar";
import "./globals.css";

export const metadata: Metadata = {
  title: "ClimatePilot — AI 天气行动助手",
  description: "今天怎么穿、要不要出门、需要准备什么",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <body className="min-h-screen">
        <AuthProvider>
          <NavBar />
          <main className="max-w-lg mx-auto px-4 py-6">
            {children}
          </main>
          <footer className="text-center text-xs text-gray-400 py-6">
            ClimatePilot — AI 天气行动助手 · 穿搭建议仅供参考
          </footer>
        </AuthProvider>
      </body>
    </html>
  );
}
