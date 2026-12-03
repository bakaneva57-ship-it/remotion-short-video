// Загрузка данных страницы: данные, ошибка, перезагрузка.
import { Component, useCallback, useEffect, useRef, useState, type ReactNode } from "react";

export function useLoad<T>(load: () => Promise<T>, deps: unknown[] = []) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const latest = useRef(0);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const run = useCallback(load, deps);
  const reload = useCallback(() => {
    const request = ++latest.current;
    setError(null);
    run().then(
      (result) => { if (request === latest.current) setData(result); },
      (e: Error) => { if (request === latest.current) setError(e.message); },
    );
  }, [run]);
  useEffect(() => {
    reload();
    return () => { latest.current++; };
  }, [reload]);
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

// Ошибка внутри страницы не гасит всю Студию: на месте страницы — что случилось, меню остаётся (4.11: пустой экран у фото-вставок).
export class PageGuard extends Component<{ children: ReactNode; resetKey: string }, { error: Error | null }> {
  state = { error: null as Error | null };
  static getDerivedStateFromError(error: Error) { return { error }; }
  componentDidUpdate(prev: { resetKey: string }) {
    if (prev.resetKey !== this.props.resetKey && this.state.error) this.setState({ error: null });
  }
  render() {
    if (!this.state.error) return this.props.children;
    return (
      <div className="empty-state" role="alert">
        <strong>Страница не открылась из-за ошибки в Студии</strong>
        {this.state.error.message}. Остальные разделы работают; сообщите Claude, что было на экране перед этим.
      </div>
    );
  }
}
