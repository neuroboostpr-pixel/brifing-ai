#!/usr/bin/env python3
"""python3 make_pdf.py data.json [папка] — личный PDF брифинга (или HTML, если PDF не собрать)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brief_core as bc  # noqa: E402


def outdir(arg):
    if arg:
        return Path(arg)
    for d in ("/mnt/user-data/outputs", "/mnt/data"):
        if Path(d).is_dir():
            return Path(d)
    return Path.cwd()


def main(argv):
    if not argv:
        sys.exit(__doc__)
    data = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    try:
        bc.validate_person(data)
    except ValueError as error:
        sys.exit(f"ОШИБКА В ДАННЫХ: {error}")
    name = bc.safe_name("Брифинг", data["company"], data["position"], data.get("name"), data["date"])
    folder = outdir(argv[1] if len(argv) > 1 else None)
    folder.mkdir(parents=True, exist_ok=True)
    try:
        path = bc.render_person_pdf(data, folder / f"{name}.pdf")
    except (ImportError, RuntimeError) as error:
        path = folder / f"{name}.html"
        path.write_text(bc.render_html(data), encoding="utf-8")
        print(f"PDF собрать не удалось ({error}). Это HTML: его можно отправить как есть.")
    print(f"ФАЙЛ: {path}")
    pairs = bc.ranked(data.get("tasks", []))
    print(f"Задач записано: {len(pairs)}")
    total = bc.total_saved(data.get("tasks", []))
    print(f"Всего освободится: {bc.hours_range(total) if total else 'пока не посчитать'} в месяц")
    for task, s in pairs:
        if s["category"] in ("first", "project"):
            print(f"- {task['title']}: {bc.CATEGORIES[s['category']]}; освободится {bc.hours_range(s['saved'])} в месяц")


if __name__ == "__main__":
    main(sys.argv[1:])
