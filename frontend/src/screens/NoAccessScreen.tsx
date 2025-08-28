// src/screens/NoAccessScreen.tsx
import React, { useState } from "react";
import AppHeader from "@/components/AppHeader";
import Card from "@/components/Card";
import Button from "@/components/Button";
import InlineAlert from "@/components/InlineAlert";
import { ShieldOffIcon, RefreshCwIcon } from "@/components/Icons";

type Props = {
  onRefresh: () => void;
  adminUsername?: string;
};

export default function NoAccessScreen({ onRefresh, adminUsername }: Props) {
  const [showAlert, setShowAlert] = useState(false);

  const handleWriteAdmin = () => {
    const username =
      adminUsername || (import.meta as any).env?.VITE_ADMIN_USERNAME || "ADMIN_USERNAME";
    const url = `https://t.me/${String(username).replace(/^@/, "")}`;
    setShowAlert(true);
    try {
      (window as any)?.Telegram?.WebApp?.openTelegramLink?.(url);
    } catch {
      window.open(url, "_blank", "noopener,noreferrer");
    }
  };

  return (
    <div className="flex min-h-dvh flex-col bg-tg-bg text-tg-text">

      <main className="flex grow items-center justify-center p-4 md:p-6">
        <Card className="w-full max-w-sm bg-tg-secondary-bg border border-tg-hint/20 shadow-[0_8px_24px_0_rgba(0,0,0,0.06)]">
          <div className="flex flex-col items-center gap-4 text-center">
            <ShieldOffIcon className="h-16 w-16 text-tg-hint" />

            <h2 className="text-2xl font-semibold">Нет доступа</h2>

            <p className="text-base text-tg-hint">
              У вас пока нет доступа к платформе. Напишите администратору, чтобы получить приглашение.
            </p>

            <div className="mt-2 flex w-full flex-col gap-3">
              <Button
                onClick={handleWriteAdmin}
                className="w-full bg-tg-button text-tg-button-text hover:opacity-90"
              >
                Написать админу
              </Button>

              <Button
                variant="ghost"
                onClick={onRefresh}
                className="w-full border border-tg-button/40 text-tg-button hover:bg-tg-secondary-bg/60"
              >
                <RefreshCwIcon className="mr-2 h-4 w-4" />
                <span className="text-sm">Обновить</span>
              </Button>
            </div>

            {showAlert && (
              <div className="mt-3 w-full text-left">
                <InlineAlert variant="success">
                  Запрос отправлен администратору. Вы получите уведомление.
                </InlineAlert>
              </div>
            )}

            <p className="mt-2 text-sm text-tg-hint">
              Если считаете, что это ошибка, попробуйте обновить или свяжитесь с поддержкой.
            </p>
          </div>
        </Card>
      </main>
    </div>
  );
}
