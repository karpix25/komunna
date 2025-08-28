import React from "react";
import clsx from "clsx";

type Props = {
  variant?: "success" | "info" | "warn" | "error";
  children: React.ReactNode;
  className?: string;
};

export default function InlineAlert({ variant = "info", className, children }: Props) {
  const map = {
    success: "bg-emerald-50 text-emerald-700 border-emerald-200",
    info: "bg-sky-50 text-sky-700 border-sky-200",
    warn: "bg-amber-50 text-amber-700 border-amber-200",
    error: "bg-rose-50 text-rose-700 border-rose-200",
  } as const;

  return (
    <div className={clsx("text-sm border rounded-xl px-3 py-2", map[variant], className)}>
      {children}
    </div>
  );
}
