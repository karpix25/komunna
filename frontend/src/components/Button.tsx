import React from "react";
import clsx from "clsx";

type Props = React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "ghost";
};

export default function Button({ variant = "primary", className, children, ...rest }: Props) {
  const base =
    "inline-flex items-center justify-center gap-2 px-4 py-2 rounded-xl transition-colors text-sm";

  const styles =
    variant === "primary"
      ? "bg-[var(--tg-button-color)] text-[var(--tg-button-text-color)] hover:opacity-90 active:opacity-80"
      : "bg-transparent text-[var(--tg-link-color)] hover:bg-[color-mix(in_srgb,var(--tg-link-color)_10%,transparent)]";

  return (
    <button className={clsx(base, styles, className)} {...rest}>
      {children}
    </button>
  );
}
