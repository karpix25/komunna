import React from "react";
import clsx from "clsx";

export default function AppHeader({ showUserBlock = false }: { showUserBlock?: boolean }) {
  return (
    <header
      className={clsx(
        "w-full sticky top-0 z-10",
        "bg-[var(--tg-header-bg-color)]/90 backdrop-blur",
        "border-b border-black/5"
      )}
    >
      <div className="max-w-5xl mx-auto px-4 h-14 flex items-center justify-between">
        <div className="font-semibold">Kommuna</div>
        {showUserBlock ? (
          <div className="flex items-center gap-3 text-sm text-[var(--tg-hint-color)]">
            <div className="w-8 h-8 rounded-full bg-black/10" />
            <span>@username</span>
          </div>
        ) : (
          <div />
        )}
      </div>
    </header>
  );
}
