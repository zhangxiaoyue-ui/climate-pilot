"use client";

import { useAuth } from "@/context/AuthContext";

export default function NavBar() {
  const { user, isAuthenticated, logout } = useAuth();

  return (
    <header className="bg-white border-b border-gray-100 sticky top-0 z-50">
      <div className="max-w-lg mx-auto px-4 h-14 flex items-center justify-between">
        <a href="/" className="font-bold text-lg text-primary-700">
          ClimatePilot
        </a>
        <nav className="flex gap-4 text-sm items-center">
          <a href="/" className="text-gray-600 hover:text-primary-600">首页</a>
          <a href="/settings" className="text-gray-600 hover:text-primary-600">设置</a>
          {isAuthenticated ? (
            <div className="flex items-center gap-3">
              <span className="text-gray-500 text-xs hidden sm:inline">{user?.email}</span>
              <button
                onClick={logout}
                className="text-gray-400 hover:text-red-500 text-xs"
              >
                退出
              </button>
            </div>
          ) : (
            <a href="/login" className="text-primary-600 hover:text-primary-700 font-medium">
              登录
            </a>
          )}
        </nav>
      </div>
    </header>
  );
}
