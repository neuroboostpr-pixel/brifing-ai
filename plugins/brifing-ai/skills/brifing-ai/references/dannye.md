# Формат data.json

Числа — числами, неизвестное — `null`. Лишние разделы (`owner`, `head`) для другой роли не добавляй.

```json
{
 "company": "Название",
 "role": "owner | head | employee",
 "position": "должность",
 "department": "отдел",
 "name": "имя или пустая строка",
 "date": "2026-01-31",
 "tasks": [
  {
   "title": "Отчёт по продажам",
   "per_month": 4,
   "minutes": 180,
   "rework_minutes": 20,
   "steps": "как делали в прошлый раз (для трёх подробных задач)",
   "data_source": "откуда данные",
   "error_cost": "что будет при ошибке",
   "who_checks": "кто заметит",
   "others": "кто ещё делает",
   "tried": "что пробовали",
   "quote": "одна фраза человека о задаче, его словами",
   "mode": "auto | draft | assist",
   "how": "2–4 предложения, как это будет работать",
   "ease": {"same_order": true, "digital": true, "quick_check": true, "cheap_error": true, "few_systems": false},
   "stop": null,
   "ready_tool": false,
   "money_risk": false,
   "wants_to_drop": true
  }
 ],
 "owner": {
  "goals": ["цель"],
  "losses": ["где теряются деньги"],
  "heads": [{"position": "РОП", "department": "Продажи", "name": "Анна"}],
  "hour_costs": [{"position": "менеджер по продажам", "month_cost": 120000}]
 },
 "head": {
  "subordinates_sinks": [{"who": "менеджеры", "task": "КП по заявкам", "estimate_hours_month": 40, "note": ""}],
  "interview_next": [{"position": "менеджер по продажам", "why": "делает КП каждый день"}]
 },
 "open_questions": ["что осталось непонятным"]
}
```

`ease`: same_order — делается каждый раз по одному порядку; digital — данные уже в электронном виде;
quick_check — результат быстро проверить; cheap_error — ошибка стоит дёшево; few_systems — не нужен
доступ к нескольким программам.
