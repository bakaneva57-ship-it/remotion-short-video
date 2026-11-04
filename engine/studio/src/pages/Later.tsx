// Разделы следующих этапов: честно говорим, что здесь будет и что уже можно сделать командой.
const PLAN: Record<string, { what: string; stage: string; now?: string }> = {
  "Входящие": { what: "клипы с телефона из iCloud, скачивание по ссылке и разбор исходников с контактными листами", stage: "Д",
    now: "tools/factory fetch <ссылка>; tools/factory footage <папка> --project <проект>" },
  "Редактор": { what: "проигрыватель ролика, ручки над каждым элементом, макеты интерфейса площадок; каждая правка — в Базу", stage: "Е" },
  "Конвейер": { what: "шаги ролика, Проверяющий и Критик, выпуск под площадки, уникализатор", stage: "Ж",
    now: "tools/factory run --list" },
  "Голоса": { what: "свой голос, Fish, локальные русские модели, словарь ударений, согласия", stage: "З" },
  "Медиатека": { what: "вставки, музыка, шрифты, фото и рефы с лицензиями", stage: "Д" },
  "Правила": { what: "общий свод, чек-лист, грабли и роадмап для чтения", stage: "Д", now: "knowledge/rules/README.md" },
};

export default function Later({ door }: { door: string }) {
  const p = PLAN[door];
  return (
    <>
      <header className="page-head"><h1>{door}</h1></header>
      <div className="empty-state">
        <strong>Раздел появится на этапе {p.stage}</strong>
        Здесь будут {p.what}.{p.now && <> Сейчас то же делается в терминале: <code>{p.now}</code></>}
      </div>
    </>
  );
}
