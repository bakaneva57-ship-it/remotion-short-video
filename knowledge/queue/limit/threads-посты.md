status: done
причина: лимит Claude ещё не обновился (23.11 22:49)

## Задача
Очередь Threads (knowledge/threads.json) пуста с 22.11 13:37, поэтому ничего не выходит. Напиши 9 постов на 3 дня (24–26.11) по правилам regime в threads.json и knowledge/research/2026-11-16-threads-прогрев-и-ведение.md: правка её речи из корпуса TG-канала (knowledge/cd/her-voice.md), не сочинять, каждый через навык humanizer, без длинных тире. Темы: контент-завод, кейс, жизнь. Положи их со status ready в threads.json так, как их берёт tools/threads_queue.py (проверь его формат), проверь tools/threads_queue.py --dry. Дальше добавь в tools/schedule.json проверку: если в очереди Threads меньше 3 постов, то сообщение tools/notify_phone.sh и автопостановка этой же задачи. Прогресс пиши в knowledge/queue/progress/threads-посты.md.

## Что уже сделано (из knowledge/queue/progress/threads-посты.md)
(записей нет)
