# Брифинг по ИИ

Помощник в чате с искусственным интеллектом. Задаёт вопросы о вашей работе, находит, где уходит время,
и собирает PDF: что в первую очередь можно передать ИИ. Один человек проходит за 20–30 минут.

Сначала проходит владелец, затем руководители (каждый отдельно), затем сотрудники, если их назвали.
Готовый файл отправьте тому, кто прислал вам брифинг.

## Как начать

Скопируйте это сообщение и отправьте своему помощнику: Claude, ChatGPT или Codex.

```
Установи мне скилл «Брифинг по ИИ» из репозитория https://github.com/neuroboostpr-pixel/brifing-ai — выполни команды из раздела «Как установить» в README. Если выполнять команды не можешь, проведи брифинг прямо здесь по файлу BRIEFING.md из того же репозитория.
```

Дальше он сам скажет, что делать. Та же памятка одной страницей:
[инструкция в PDF](https://github.com/neuroboostpr-pixel/brifing-ai/releases/latest/download/instrukciya.pdf).

## Как установить

Эти шаги может выполнить сам помощник, если умеет запускать команды.

**Claude Code** — две команды в терминале (это штатные команды Claude Code для плагинов из GitHub,
[документация](https://code.claude.com/docs/en/plugins/install)):

```
claude plugin marketplace add neuroboostpr-pixel/brifing-ai
claude plugin install brifing-ai@iqido
```

**Codex** — две команды в терминале:

```
codex plugin marketplace add neuroboostpr-pixel/brifing-ai
codex plugin add brifing-ai@iqido
```

Если команды `claude` или `codex` не находятся: скачайте [brifing-ai.zip](https://github.com/neuroboostpr-pixel/brifing-ai/releases/latest/download/brifing-ai.zip) и
распакуйте в папку `.claude/skills` (Claude Code) или `.agents/skills` (Codex) в домашней папке.

После установки откройте новый чат и напишите: **Начать брифинг по ИИ**.

**Обычный чат, где команды запускать нельзя** (claude.ai, ChatGPT и другие). Устанавливать не нужно:
помощник открывает файл https://raw.githubusercontent.com/neuroboostpr-pixel/brifing-ai/main/BRIEFING.md и проводит брифинг по нему прямо в этом чате. Если открыть ссылку он не
может, скачайте [этот файл](https://github.com/neuroboostpr-pixel/brifing-ai/releases/latest/download/brifing-ai-one-file.md), приложите в чат и напишите
«Проведи брифинг по приложенному файлу».

**Загрузить скилл в свой аккаунт** (по желанию), файл [brifing-ai.zip](https://github.com/neuroboostpr-pixel/brifing-ai/releases/latest/download/brifing-ai.zip):

- приложение Claude и claude.ai: включите Settings → Capabilities → «Code execution and file creation»,
  затем Plugins → «Add» → «Upload plugin» (или Customize → Skills → «+» → «Create skill» → «Upload a skill»);
- Gemini: «Навыки» → «Создать» → «Загрузить»;
- ChatGPT Business, Enterprise, Edu: «Плагины» → «Каталог плагинов» → «Навыки».

## Что с ответами

Скилл никуда их не отправляет: разговор остаётся в вашем чате с выбранным сервисом, а файл вы передаёте
сами. Не пишите в ответах пароли и личные данные клиентов.

В Claude Code и Codex для PDF нужны библиотеки `reportlab` и `pypdf`. Если их нет, помощник спросит,
можно ли установить; без них он соберёт HTML-файл, его тоже можно отправить.

---

Разработано Кириллом Безиковым · IQIDO. Шрифт Golos Text — по лицензии [SIL OFL 1.1](OFL.txt).
