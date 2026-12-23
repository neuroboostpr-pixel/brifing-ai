"""Расчёт часов и сборка документов брифинга по ИИ.

Все цифры считаются здесь, а не моделью: так они одинаковые у всех и не придумываются.
"""
import base64
import html
import io
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

SIGNATURE = "Разработано Кириллом Безиковым · IQIDO"
ATTACHMENT = "brief.json"
HOURS_PER_MONTH = 165

# (минимум, максимум) доли времени, которая освобождается. Это допущения, не замеры.
MODES = {
    "auto": (0.50, 0.80, "Делается само, человек проверяет"),
    "draft": (0.20, 0.50, "ИИ готовит черновик, человек доделывает"),
    "assist": (0.05, 0.25, "ИИ подсказывает и ищет"),
}
STOPS = {
    "removable": "задачу можно просто убрать",
    "needs_order": "сначала нужно навести порядок в самом процессе",
    "rare": "задача редкая и короткая",
    "risky": "ошибка дорогая, а проверить результат нечем",
}
EASE_KEYS = ("same_order", "digital", "quick_check", "cheap_error", "few_systems")
CATEGORIES = {
    "first": "выгодно и несложно: делать первым",
    "project": "выгодно, но сложно: отдельный проект",
    "optional": "несложно, но выгоды мало: по желанию",
    "measure": "не хватает цифр: сначала замерить",
    "skip": "сложно и выгоды мало: не трогать",
    "no": "пока не отдавать ИИ",
}
ORDER = list(CATEGORIES)
ROLES = {"owner": "владелец", "head": "руководитель", "employee": "сотрудник"}


# ---------- расчёт ----------

def _number(value, field, where):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise ValueError(f"{where}: {field} должно быть неотрицательным числом или null, а пришло {value!r}")
    return float(value)


def validate_person(data):
    for key in ("company", "role", "position", "date"):
        if not str(data.get(key) or "").strip():
            raise ValueError(f"не заполнено поле {key}")
    if data["role"] not in ROLES:
        raise ValueError(f"role должно быть одним из {list(ROLES)}")
    if not isinstance(data.get("tasks", []), list):
        raise ValueError("tasks должен быть списком")
    for i, t in enumerate(data.get("tasks", []), 1):
        where = f"задача {i} «{t.get('title', '')}»"
        if not str(t.get("title") or "").strip():
            raise ValueError(f"задача {i}: нет названия title")
        for field in ("per_month", "minutes", "rework_minutes"):
            _number(t.get(field), field, where)
        if t.get("mode") not in (None, *MODES):
            raise ValueError(f"{where}: mode должно быть одним из {list(MODES)}")
        if t.get("stop") not in (None, "", *STOPS):
            raise ValueError(f"{where}: stop должно быть null или одним из {list(STOPS)}")
    for item in (data.get("owner") or {}).get("hour_costs", []):
        _number(item.get("month_cost"), "month_cost", "owner.hour_costs")
    for item in (data.get("head") or {}).get("subordinates_sinks", []):
        _number(item.get("estimate_hours_month"), "estimate_hours_month", "head.subordinates_sinks")


def ease_level(ease):
    ease = ease or {}
    known = [ease.get(k) for k in EASE_KEYS if ease.get(k) is not None]
    if not known:
        return "не оценено"
    yes = sum(1 for v in known if v)
    return "просто" if yes >= 4 else "средне" if yes >= 2 else "сложно"


def score(t):
    per_month, minutes = t.get("per_month"), t.get("minutes")
    was = None
    if per_month is not None and minutes is not None:
        was = round(per_month * (minutes + (t.get("rework_minutes") or 0)) / 60, 1)
    mode = t.get("mode") or "assist"
    stop = t.get("stop") or None
    if stop == "rare" and per_month is not None and per_month > 2:
        stop = None
    level = ease_level(t.get("ease"))
    saved = None
    if was is not None and not stop:
        low, high, _ = MODES[mode]
        saved = (round(was * low, 1), round(was * high, 1))
    if stop:
        category = "no"
    elif saved is None:
        category = "measure"
    else:
        profitable = (saved[0] + saved[1]) / 2 >= 4 or bool(t.get("money_risk"))
        hard = level == "сложно"
        category = ("project" if hard else "first") if profitable else ("skip" if hard else "optional")
    return {"was": was, "saved": saved, "ease": level, "category": category, "mode": mode, "stop": stop}


def ranked(tasks):
    def key(pair):
        t, s = pair
        mid = sum(s["saved"]) / 2 if s["saved"] else 0
        return (ORDER.index(s["category"]), not t.get("wants_to_drop"), -mid)

    return sorted(((t, score(t)) for t in tasks), key=key)


def total_saved(tasks):
    """Сумма вилок по задачам, где есть что ускорить. Считается здесь, чтобы модель не складывала сама."""
    good = [s["saved"] for _, s in ranked(tasks) if s["category"] in ("first", "project", "optional")]
    if not good:
        return None
    return (round(sum(x[0] for x in good), 1), round(sum(x[1] for x in good), 1))


def lower_first(text):
    return text if text.startswith("ИИ") else text[:1].lower() + text[1:]


# ---------- оформление чисел ----------

def num(x):
    if x is None:
        return "нет данных"
    if x >= 3 or x == int(x):
        return f"{x:.0f}"
    return f"{x:.1f}".replace(".", ",")


def hours_range(pair):
    if not pair:
        return "нет данных"
    low, high = num(pair[0]), num(pair[1])
    return f"{low}–{high} ч" if low != high else f"{low} ч"


def rub(x):
    return f"{round(x, -2):,.0f}".replace(",", " ") + " ₽"


def safe_name(*parts):
    text = "_".join(str(p).strip() for p in parts if p)
    return re.sub(r"[^\w\-]+", "_", text, flags=re.U).strip("_")[:120]


# ---------- содержание личного документа ----------

def person_blocks(data):
    """Документ как список блоков: из него делаются и PDF, и HTML."""
    validate_person(data)
    pairs = ranked(data.get("tasks", []))
    who = " · ".join(x for x in (data.get("name"), data["position"], data.get("department")) if x)
    out = [("title", "Брифинг по ИИ: что забрать из рутины первым"),
           ("sub", f"{data['company']} · {who} · {ROLES[data['role']]} · {data['date']}"),
           ("p", "Это про ускорение работы: где уходит время и что из этого можно облегчить. "
                 "Цифры о работе названы мной, экономия посчитана по общим допущениям и проверяется замером.")]

    first = [(t, s) for t, s in pairs if s["category"] == "first"]
    heading = "С чего начать"
    if not first:
        first = [(t, s) for t, s in pairs if s["category"] == "project"]
        heading = "Главные кандидаты (каждый это отдельный проект)"
    if first:
        out.append(("h", heading))
        for i, (t, s) in enumerate(first[:3], 1):
            out.append(("h3", f"{i}. {t['title']}"))
            how = "хватит обычной программы, ИИ не нужен" if t.get("ready_tool") else lower_first(MODES[s["mode"]][2])
            out.append(("small", f"{CATEGORIES[s['category']]} · {how}"))
            if t.get("how"):
                out.append(("p", f"Как это будет работать: {t['how']}"))
            out.append(("p", f"Сейчас: {num(s['was'])} ч в месяц. Освободится: {hours_range(s['saved'])} в месяц (наша оценка)."))

    if pairs:
        rows = [[t["title"], num(t.get("per_month")),
                 num(None if t.get("minutes") is None else t["minutes"] + (t.get("rework_minutes") or 0)),
                 num(s["was"])] for t, s in pairs]
        out.append(("h", "Мои задачи (с моих слов)"))
        out.append(("table", ["Задача", "Раз в месяц", "Минут на раз", "Часов в месяц"], rows, (0.52, 0.16, 0.16, 0.16)))

    total = total_saved(data.get("tasks", []))
    if total:
        out.append(("p", f"Всего: {hours_range(total)} в месяц по задачам, где есть что ускорить (наша оценка)."))

    shown = {id(t) for t, _ in first[:3]}

    def listing(title, items, text):
        if items:
            out.append(("h", title))
            out.append(("bullets", [text(t, s) for t, s in items]))

    listing("Ускорить без ИИ: обычной программой или таблицей",
            [(t, s) for t, s in pairs if t.get("ready_tool") and not s["stop"] and id(t) not in shown],
            lambda t, s: f"{t['title']}: {t.get('how') or 'готовый инструмент'} Освободится {hours_range(s['saved'])} в месяц.")
    listing("Что ещё стоит сделать позже",
            [(t, s) for t, s in pairs if s["category"] in ("first", "project", "optional")
             and id(t) not in shown and not t.get("ready_tool")],
            lambda t, s: f"{t['title']}: {CATEGORIES[s['category']]}, {hours_range(s['saved'])} в месяц.")
    listing("Что пока не отдавать ИИ и почему",
            [(t, s) for t, s in pairs if s["category"] in ("no", "skip")],
            lambda t, s: f"{t['title']}: {STOPS[s['stop']] if s['stop'] else 'сложно сделать, а освободит мало'}.")
    listing("Сначала замерить: неделю записывать, сколько уходит времени",
            [(t, s) for t, s in pairs if s["category"] == "measure"],
            lambda t, s: t["title"])

    owner = data.get("owner") or {}
    if owner.get("goals"):
        out += [("h", "Цели компании"), ("bullets", owner["goals"])]
    if owner.get("losses"):
        out += [("h", "Где теряются деньги и заявки"), ("bullets", owner["losses"])]
    if owner.get("heads"):
        out += [("h", "Кому из руководителей пройти брифинг"),
                ("table", ["Должность", "Отдел", "Имя"],
                 [[h.get("position", ""), h.get("department", ""), h.get("name", "")] for h in owner["heads"]],
                 (0.4, 0.35, 0.25))]
    if owner.get("hour_costs"):
        out += [("h", "Сколько стоит месяц работы (не пересылайте этот файл сотрудникам)"),
                ("table", ["Должность", "В месяц с налогами"],
                 [[c.get("position", ""), rub(c["month_cost"]) if c.get("month_cost") else "нет данных"]
                  for c in owner["hour_costs"]], (0.6, 0.4))]

    head = data.get("head") or {}
    if head.get("subordinates_sinks"):
        rows = [[x.get("who", ""), x.get("task", ""), num(x.get("estimate_hours_month")), x.get("note", "")]
                for x in head["subordinates_sinks"]]
        out += [("h", "Где уходит время у подчинённых (оценка руководителя)"),
                ("table", ["Кто", "Задача", "Ч в месяц", "Комментарий"], rows, (0.2, 0.38, 0.12, 0.3))]
    if head.get("interview_next"):
        out += [("h", "Кому из сотрудников пройти брифинг"),
                ("bullets", list(dict.fromkeys(f"{x.get('position', '')}: {x.get('why', '')}"
                                               for x in head["interview_next"])))]

    if data.get("open_questions"):
        out += [("h", "Что осталось уточнить"), ("bullets", data["open_questions"])]

    labels = (("steps", "Как делается сейчас"), ("data_source", "Откуда данные"), ("error_cost", "Если ошибиться"),
              ("who_checks", "Кто заметит ошибку"), ("others", "Кто ещё это делает"), ("tried", "Что уже пробовали"),
              ("quote", "Моими словами"))
    details = [(t, s) for t, s in pairs if any(t.get(k) for k, _ in labels)]
    if details:
        out.append(("h", "Приложение: подробности ответов"))
        for t, s in details:
            out.append(("h3", t["title"]))
            out += [("small", f"{label}: {t[k]}") for k, label in labels if t.get(k)]
            out.append(("small", f"Простота: {s['ease']}."))

    out += [("h", "Что дальше"),
            ("p", "Отправьте этот файл тому, кто прислал вам брифинг. Из ответов нескольких людей "
                  "соберут общий план и обсудят его с вами.")]
    return out


# ---------- PDF и HTML ----------

def _fonts():
    """(обычный, жирный) — пути или файлы в памяти.

    Сначала встроенный шрифт font_data.py: Gemini не принимает .ttf в скиллах, а .py принимает.
    """
    try:
        import font_data

        raw = base64.b64decode(font_data.GOLOS_TEXT)
        return io.BytesIO(raw), io.BytesIO(raw)
    except ImportError:
        pass
    here = Path(__file__).resolve().parent
    local = here / "fonts" / "GolosText.ttf"
    if local.exists():
        return str(local), str(local)
    pairs = []
    for root in ("/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu"):
        pairs.append((Path(root) / "DejaVuSans.ttf", Path(root) / "DejaVuSans-Bold.ttf"))
    for root in ("/System/Library/Fonts/Supplemental", "C:/Windows/Fonts"):
        pairs.append((Path(root) / "Arial.ttf", Path(root) / "Arial Bold.ttf"))
    for regular, bold in pairs:
        if regular.exists() and bold.exists():
            return str(regular), str(bold)
    raise RuntimeError("нет шрифта с русскими буквами: используйте render_html")


def write_pdf(blocks, path, attach=None, title="Брифинг по ИИ"):
    from reportlab.lib.colors import HexColor, white
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    regular, bold = _fonts()
    pdfmetrics.registerFont(TTFont("R", regular))
    pdfmetrics.registerFont(TTFont("B", bold))
    pdfmetrics.registerFontFamily("R", normal="R", bold="B", italic="R", boldItalic="B")

    ink, accent, grey, line = HexColor("#1b2430"), HexColor("#2347d9"), HexColor("#667085"), HexColor("#d9dee8")

    def style(name, size, lead, font="R", color=ink, before=0, after=4, **kw):
        return ParagraphStyle(name, fontName=font, fontSize=size, leading=lead, textColor=color,
                              spaceBefore=before, spaceAfter=after, **kw)

    styles = {
        "title": style("title", 19, 24, "B", after=4),
        "sub": style("sub", 9.5, 13, color=grey, after=10),
        "h": style("h", 13, 17, "B", accent, before=12, after=6, keepWithNext=1),
        "h3": style("h3", 11, 15, "B", before=6, after=2, keepWithNext=1),
        "p": style("p", 10, 14.5),
        "small": style("small", 8.8, 12.5, color=grey, after=2),
        "cell": style("cell", 8.8, 11.5, after=0),
        "head": style("head", 8.8, 11.5, "B", after=0),
        "bullet": style("bullet", 10, 14.5, after=2, leftIndent=10, bulletIndent=0),
    }

    def para(text, name):
        safe = escape(str(text)).replace("\n", "<br/>")
        safe = re.sub(r"https://[\w./-]*[\w/]", r'<link href="\g<0>" color="#2347d9">\g<0></link>', safe)
        return Paragraph(safe, styles[name])

    width = A4[0] - 36 * mm
    story = []
    for block in blocks:
        kind = block[0]
        if kind == "bullets":
            story += [Paragraph(escape(str(x)), styles["bullet"], bulletText="•") for x in block[1]]
        elif kind == "table":
            _, header, rows, widths = block
            cells = [[para(c, "head") for c in header]] + [[para(c, "cell") for c in r] for r in rows]
            table = Table(cells, colWidths=[width * w for w in widths], repeatRows=1, splitInRow=1)
            table.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BACKGROUND", (0, 0), (-1, 0), HexColor("#eef1fb")),
                ("BACKGROUND", (0, 1), (-1, -1), white),
                ("LINEBELOW", (0, 0), (-1, -1), 0.5, line),
                ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]))
            story += [table, Spacer(1, 4)]
        elif kind == "chat":  # пример разговора: [(кто, текст)], «Вы» справа, помощник слева
            for who, text in block[1]:
                mine = who == "Вы"
                bubble = Table([[[para(who, "head"), para(text, "cell")]]], colWidths=[width * 0.8],
                               hAlign="RIGHT" if mine else "LEFT")
                bubble.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, -1), HexColor("#e7edff" if mine else "#f1f2f5")),
                    ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                    ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                    ("ROUNDEDCORNERS", [7, 7, 7, 7]),
                ]))
                story += [bubble, Spacer(1, 5)]
        elif kind == "image":  # ("image", путь, доля ширины), с рамкой
            _, source, share = block
            from reportlab.lib.utils import ImageReader

            w, h = ImageReader(str(source)).getSize()
            picture = Image(str(source), width=width * share, height=width * share * h / w)
            frame = Table([[picture]], colWidths=[width * share + 2], hAlign="CENTER")
            frame.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, line), ("LEFTPADDING", (0, 0), (-1, -1), 1),
                                       ("RIGHTPADDING", (0, 0), (-1, -1), 1), ("TOPPADDING", (0, 0), (-1, -1), 1),
                                       ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
            story += [frame, Spacer(1, 6)]
        else:
            story.append(para(block[1], kind))

    def footer(canvas, doc):
        canvas.setFont("R", 8)
        canvas.setFillColor(grey)
        canvas.drawString(18 * mm, 10 * mm, SIGNATURE)
        canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, str(doc.page))

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=18 * mm, title=title, author=SIGNATURE)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(buffer.getvalue())
    if attach is not None:
        try:
            _attach(path, attach)
        except ImportError:
            pass
    return path


def _attach(path, data):
    from pypdf import PdfReader, PdfWriter

    writer = PdfWriter()
    writer.append(PdfReader(io.BytesIO(path.read_bytes())))
    writer.add_attachment(ATTACHMENT, json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8"))
    with path.open("wb") as f:
        writer.write(f)


def read_attached(path):
    """Вернуть вложенный JSON из PDF или HTML брифинга, иначе None."""
    if Path(path).suffix.lower() in (".html", ".htm"):
        found = HTML_DATA.search(Path(path).read_text(encoding="utf-8"))
        return found.group(1) if found else None
    from pypdf import PdfReader

    found = PdfReader(str(path)).attachments.get(ATTACHMENT)
    return found[0].decode("utf-8") if found else None


def render_person_pdf(data, path):
    return write_pdf(person_blocks(data), path, attach=data)


def blocks_to_html(blocks, title="Брифинг по ИИ"):
    e = lambda x: html.escape(str(x))
    body = []
    for block in blocks:
        kind = block[0]
        if kind == "bullets":
            body.append("<ul>" + "".join(f"<li>{e(x)}</li>" for x in block[1]) + "</ul>")
        elif kind == "table":
            head = "".join(f"<th>{e(c)}</th>" for c in block[1])
            rows = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in block[2])
            body.append(f"<table><tr>{head}</tr>{rows}</table>")
        else:
            tag = {"title": "h1", "sub": "p class=s", "h": "h2", "h3": "h3", "p": "p", "small": "p class=s"}[kind]
            body.append(f"<{tag}>{e(block[1])}</{tag.split()[0]}>")
    css = ("body{font:15px/1.5 system-ui,sans-serif;color:#1b2430;max-width:760px;margin:30px auto;padding:0 16px}"
           "h2{color:#2347d9;font-size:18px}.s{color:#667085;font-size:13px}"
           "table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #d9dee8;padding:6px;"
           "text-align:left;vertical-align:top}footer{margin-top:30px;color:#667085;font-size:12px}")
    return (f"<!DOCTYPE html><meta charset=utf-8><title>{e(title)}</title><style>{css}</style>"
            + "".join(body) + f"<footer>{e(SIGNATURE)}</footer>")


HTML_DATA = re.compile(r'<script type="application/json" id="brief">(.*?)</script>', re.S)


def render_html(data):
    # Данные лежат внутри файла, чтобы общий план собирался и без PDF. "<" прячем, чтобы не закрыть тег.
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return (blocks_to_html(person_blocks(data))
            + f'<script type="application/json" id="brief">{payload}</script>')
