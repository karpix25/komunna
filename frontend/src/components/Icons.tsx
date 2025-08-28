import React from "react";

export const ShieldOffIcon = ({ className = "w-6 h-6" }: { className?: string }) => (
  <svg className={className} viewBox="0 0 24 24" fill="none">
    <path d="M12 22c4-1.5 8-5 8-10V7l-8-4-8 4v5c0 5 4 8.5 8 10Z" stroke="currentColor" strokeWidth="1.5"/>
    <path d="m3 3 18 18" stroke="currentColor" strokeWidth="1.5" />
  </svg>
);

export const RefreshCwIcon = ({ className = "w-5 h-5" }: { className?: string }) => (
  <svg className={className} viewBox="0 0 24 24" fill="none">
    <path d="M21 12a9 9 0 1 1-2.64-6.36M21 3v6h-6" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
  </svg>
);
