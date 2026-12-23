# Брифинг по ИИ

Помощник в чате с искусственным интеллектом. Задаёт вопросы о вашей работе, находит, где уходит время,
и собирает PDF: что в первую очередь можно передать ИИ. Один человек проходит за 20–30 минут.

Сначала проходит владелец, затем руководители (каждый отдельно), затем сотрудники, если их назвали.
Готовый файл отправьте тому, кто прислал вам брифинг.

**[Инструкция в PDF](https://github.com/neuroboostpr-pixel/brifing-ai/releases/latest/download/instrukciya.pdf)** — по шагам, для любого из способов ниже.

## Claude Code

В чате Claude Code введите две команды по очереди:

```
/plugin marketplace add neuroboostpr-pixel/brifing-ai
```

```
/plugin install brifing-ai@iqido
```

Откройте новый чат и напишите: **Начать брифинг по ИИ**.

## Codex

В терминале две команды по очереди:

```
codex plugin marketplace add neuroboostpr-pixel/brifing-ai
```

```
codex plugin add brifing-ai@iqido
```

Откройте новый чат Codex и напишите: **Начать брифинг по ИИ**.

Без терминала: напишите в чате Codex

```
$skill-installer install https://github.com/neuroboostpr-pixel/brifing-ai/tree/main/plugins/brifing-ai/skills/brifing-ai
```

## Приложение Claude или claude.ai

1. Скачайте [brifing-ai.zip](https://github.com/neuroboostpr-pixel/brifing-ai/releases/latest/download/brifing-ai.zip). Распаковывать не нужно.
2. Settings → Capabilities: включите «Code execution and file creation».
3. Plugins → «Add» → «Upload plugin» и выберите скачанный файл. Если в боковой панели вместо этого есть
   Customize: Customize → Skills → «+» → «Create skill» → «Upload a skill».
4. В новом чате напишите: **Начать брифинг по ИИ**.

## Gemini, ChatGPT и другие чаты

- Gemini: [brifing-ai.zip](https://github.com/neuroboostpr-pixel/brifing-ai/releases/latest/download/brifing-ai.zip), раздел «Навыки» → «Создать» → «Загрузить».
- ChatGPT Business, Enterprise, Edu: тот же файл, «Плагины» → «Каталог плагинов» → «Навыки».
- Без установки, в любом чате: приложите
  [файл с брифингом](https://github.com/neuroboostpr-pixel/brifing-ai/releases/latest/download/brifing-ai-one-file.md) и напишите «Проведи брифинг по приложенному файлу».

## Что с ответами

Скилл никуда их не отправляет: разговор остаётся в вашем чате с выбранным сервисом, а файл вы передаёте
сами. Не пишите в ответах пароли и личные данные клиентов.

В Claude Code и Codex для PDF нужны библиотеки `reportlab` и `pypdf`. Если их нет, помощник спросит,
можно ли установить; без них он соберёт HTML-файл, его тоже можно отправить.

---

Разработано Кириллом Безиковым · IQIDO. Шрифт Golos Text — по лицензии [SIL OFL 1.1](OFL.txt).
