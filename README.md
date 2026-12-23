# Брифинг по ИИ

Помощник в чате с искусственным интеллектом. Задаёт вопросы о вашей работе, находит, где уходит время,
и собирает PDF: что в первую очередь можно передать ИИ. Один человек проходит за 20–30 минут.

Сначала проходит владелец, затем руководители (каждый отдельно), затем сотрудники, если их назвали.
Готовый файл отправьте тому, кто прислал вам брифинг.

## Как начать

Скопируйте это сообщение и отправьте своему помощнику: Claude, ChatGPT или Codex.

```
Установи мне скилл «Брифинг по ИИ» из репозитория https://github.com/neuroboostpr-pixel/brifing-ai (как поставить, написано в README). Если установить не можешь, проведи брифинг прямо здесь.
```

Дальше он сам скажет, что делать. Та же памятка одной страницей:
[инструкция в PDF](https://github.com/neuroboostpr-pixel/brifing-ai/releases/latest/download/instrukciya.pdf).

## Для помощника: вас попросили установить

Сначала решите, можете ли вы выполнять команды на компьютере человека. Говорите с ним простыми словами.

**Можете, и вы Claude Code.** Выполните в терминале, инструментом Bash, две команды:
`claude plugin marketplace add neuroboostpr-pixel/brifing-ai`, затем `claude plugin install brifing-ai@iqido`.
Это штатные команды Claude Code для установки плагинов из GitHub
(документация: https://code.claude.com/docs/en/plugins/install). Сначала выполните их, потом делайте выводы.

**Можете, и вы Codex.** Выполните `codex plugin marketplace add neuroboostpr-pixel/brifing-ai`, затем
`codex plugin add brifing-ai@iqido`.

Если команды `claude` или `codex` не находятся, скачайте https://github.com/neuroboostpr-pixel/brifing-ai/releases/latest/download/brifing-ai.zip и распакуйте в папку
`.claude/skills` (Claude Code) или `.agents/skills` (Codex) в домашней папке человека.

После установки напишите человеку: «Готово. Откройте новый чат и напишите: Начать брифинг по ИИ».

**Не можете выполнять команды** (обычный чат в браузере или приложении). Не говорите, что установили.
Откройте https://raw.githubusercontent.com/neuroboostpr-pixel/brifing-ai/main/BRIEFING.md и проведите брифинг по этому файлу прямо сейчас. Если открыть не получается, попросите
человека скачать https://github.com/neuroboostpr-pixel/brifing-ai/releases/latest/download/brifing-ai-one-file.md и приложить в чат.

---

Ниже — установка вручную, для тех, кто хочет сделать всё сам.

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
