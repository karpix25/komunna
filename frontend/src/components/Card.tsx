import React from "react";
import clsx from "clsx";

export default function Card({ className, children }: { className?: string; children: React.ReactNode }) {
  return (
    <div
      className={clsx(
        "rounded-2xl shadow-sm p-6",
        "bg-[var(--tg-secondary-bg-color)] text-[var(--tg-text-color)]",
        className
      )}
    >
      {children}
    </div>
  );
}
