// Загрузка данных страницы: данные, ошибка, перезагрузка.
import { useCallback, useEffect, useState } from "react";

export function useLoad<T>(load: () => Promise<T>, deps: unknown[] = []) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const run = useCallback(load, deps);
  const reload = useCallback(() => {
    setError(null);
    run().then(setData, (e: Error) => setError(e.message));
  }, [run]);
  useEffect(reload, [reload]);
  return { data, error, reload };
}

export function Problem({ error }: { error: string }) {
  return (
    <div className="empty-state" role="alert">
      <strong>Не удалось загрузить данные</strong>
      {error}. Проверьте, что Студия запущена: tools/factory studio
    </div>
  );
}
