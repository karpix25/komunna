import { useCallback, useEffect, useState } from "react";

type BootstrapResponse = {
  user: any;
  communities: any[];
};

// простой GET c Authorization: initData
async function request<T = any>(endpoint: string, initData?: string) {
  const res = await fetch(endpoint, {
    headers: {
      Accept: "application/json",
      "ngrok-skip-browser-warning": "true",
      ...(initData ? { Authorization: initData } : {}),
    },
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return (await res.json()) as T;
}

export function useBootstrap(initData: string | null) {
  // ❗️ Хуки ВСЕГДА на верхнем уровне
  const [data, setData] = useState<BootstrapResponse | null>(null);
  const [error, setError] = useState<Error | undefined>(undefined);
  const [loading, setLoading] = useState<boolean>(false);

  const load = useCallback(async () => {
    if (!initData) return;       // допускаем отсутствие initData без сбоев
    setLoading(true);
    setError(undefined);
    try {
      const resp = await request<BootstrapResponse>("/api/v1/auth/me/bootstrap", initData);
      setData(resp);
    } catch (e: any) {
      setError(e);
      setData(null);
    } finally {
      setLoading(false);
    }
  }, [initData]);

  useEffect(() => {
    if (initData) load();        // фетч только когда initData появится
  }, [initData, load]);

  return { bootstrap: data, error, loading, refresh: load };
}
