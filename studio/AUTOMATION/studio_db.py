#!/usr/bin/env python3
"""RIVON Media Studio — production database (SQLite).

One file: studio/studio.db (committed to the repo, so every cloud session
sees the same queue). Only one writer at a time: take the lock first.

  python3 studio_db.py init                      create tables (idempotent)
  python3 studio_db.py seed-plan                 load the 30-day plan (60 topics) once
  python3 studio_db.py list [--stage S]          show the queue
  python3 studio_db.py next [--n 2]              next videos to produce (pillar-balanced)
  python3 studio_db.py stage ID STAGE [--note T] move a video through the pipeline
  python3 studio_db.py source ID URL "fact"      store a source for a claim
  python3 studio_db.py qa ID REVIEWER JSON VERDICT [--note T]
  python3 studio_db.py render ID KIND MINUTES [--runner R]
  python3 studio_db.py spend KIND AMOUNT UNIT [--note T]   (elevenlabs_chars, actions_minutes …)
  python3 studio_db.py report [--day YYYY-MM-DD]  daily report as markdown
  python3 studio_db.py lock NAME / unlock NAME    cooperative lock (stale after 6 h)
"""
import os, argparse, datetime as dt, json, os, re, sqlite3, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "..", "studio.db")
STAGES = ["IDEA", "RESEARCH", "SCRIPT", "SCRIPT_APPROVAL", "STORYBOARD", "ASSET_CHECK", "ANIMATIC", "PREVIEW",
          "REVIEW", "FINAL_RENDER", "AUDIO_MIX", "QA", "READY", "PUBLISHED", "REWORK", "ON_HOLD", "DROPPED"]
PILLARS = {"Akademia": 0.30, "Motion": 0.30, "Detail": 0.20, "Projects": 0.20}
READY_MIN_SCORE = 90

SCHEMA = """
CREATE TABLE IF NOT EXISTS videos(
  id TEXT PRIMARY KEY,            -- RVN-0001
  slug TEXT UNIQUE NOT NULL,      -- dedupe key
  pillar TEXT NOT NULL CHECK(pillar IN ('Akademia','Motion','Detail','Projects')),
  plan_day INTEGER, plan_slot TEXT,
  title_ru TEXT NOT NULL, title_pl TEXT,
  stage TEXT NOT NULL DEFAULT 'IDEA',
  score INTEGER, voice INTEGER DEFAULT 0,
  folder TEXT,                     -- studio/IN_PRODUCTION/RVN-0001 …
  created TEXT NOT NULL, updated TEXT NOT NULL, notes TEXT);
CREATE TABLE IF NOT EXISTS history(video_id TEXT, ts TEXT, stage TEXT, note TEXT);
CREATE TABLE IF NOT EXISTS sources(video_id TEXT, url TEXT, fact TEXT, ts TEXT);
CREATE TABLE IF NOT EXISTS qa(video_id TEXT, ts TEXT, reviewer TEXT, scores TEXT, total INTEGER,
  verdict TEXT CHECK(verdict IN ('READY','REVIEW','REWORK')), note TEXT);
CREATE TABLE IF NOT EXISTS renders(video_id TEXT, ts TEXT, kind TEXT, minutes REAL, runner TEXT);
CREATE TABLE IF NOT EXISTS spend(ts TEXT, kind TEXT, amount REAL, unit TEXT, note TEXT);
CREATE TABLE IF NOT EXISTS locks(name TEXT PRIMARY KEY, ts TEXT, owner TEXT);
CREATE TABLE IF NOT EXISTS log(ts TEXT, level TEXT, msg TEXT);
"""

# 30-day plan from the owner's directive (07.12.2026): day, slot, pillar, title (RU)
PLAN = [
 (1,"A","Akademia","Три вопроса продавцу древесины"),(1,"B","Motion","Идеальная макросборка тройного соединения"),
 (2,"A","Detail","Что можно построить с системой RIVON"),(2,"B","Projects","Преобразование пустой террасы обычного польского дома"),
 (3,"A","Akademia","Обработка древесины до монтажа"),(3,"B","Motion","Сборка перголы под натуральные звуки"),
 (4,"A","Detail","Назначение основания деревянного столба"),(4,"B","Motion","Переход от макрокадра соединителя к целому навесу"),
 (5,"A","Akademia","Защита свежих торцов после распила"),(5,"B","Projects","Пергола для семейных ужинов"),
 (6,"A","Akademia","Фактические размеры древесины и совместимость с соединителем"),(6,"B","Motion","Сборка конструкции в непрерывном движении камеры"),
 (7,"A","Detail","Где находятся соединители в готовой перголе"),(7,"B","Projects","Открытая терраса или зона с приватными стенами"),
 (8,"A","Akademia","Масло, лазурь и краска — различия"),(8,"B","Motion","Синхронное движение элементов верхней рамы"),
 (9,"A","Detail","Устройство одного углового соединения в разрезе"),(9,"B","Motion","Древесина и металл в макрокадрах"),
 (10,"A","Akademia","Планирование места под стол и стулья"),(10,"B","Projects","Компактная терраса у небольшого дома"),
 (11,"A","Akademia","Что проверить у древесины при покупке"),(11,"B","Motion","Кинематографическая сборка навеса"),
 (12,"A","Detail","Из каких соединителей состоит конкретная пергола"),(12,"B","Projects","Три варианта расположения мебели"),
 (13,"A","Akademia","Что учитывать при выборе покрытия перголы"),(13,"B","Motion","Готовая конструкция превращается в комплект элементов"),
 (14,"A","Detail","Как расположены крепёжные элементы в узле RIVON"),(14,"B","Motion","ASMR соединения балок в светлой студии"),
 (15,"A","Akademia","Как предусмотреть место для открытия дверей автомобиля"),(15,"B","Projects","Навес, подходящий по стилю к фасаду дома"),
 (16,"A","Akademia","Как выбрать цвет древесины с учётом внешнего вида дома"),(16,"B","Motion","Деревянная рама собирается в вечернем саду"),
 (17,"A","Detail","Зачем разные формы соединителей в одной системе"),(17,"B","Projects","Пергола с вертикальными ламелями"),
 (18,"A","Akademia","Как защитить древесину во время хранения до монтажа"),(18,"B","Motion","Установка последнего элемента и раскрытие готовой конструкции"),
 (19,"A","Detail","Скрытые поверхности внутри металлического узла"),(19,"B","Motion","Переход от CAD-модели к фотореалистичному соединению"),
 (20,"A","Akademia","Особенности сезонного осмотра деревянной перголы"),(20,"B","Projects","Вечерняя терраса с архитектурным освещением"),
 (21,"A","Akademia","Какие инструменты понадобятся для выбранной конструкции"),(21,"B","Motion","Студийная сборка с акцентом на материал и звук"),
 (22,"A","Detail","Как соединители располагаются в автомобильном навесе"),(22,"B","Projects","Навес с концептуальной зоной хранения"),
 (23,"A","Akademia","Чем отличается строганая древесина от необработанной"),(23,"B","Motion","Бесшовная сборка и разборка одного узла"),
 (24,"A","Detail","От оригинальной CAD-модели до её места в конструкции"),(24,"B","Motion","Переход между разными конструкциями через одинаковый ракурс соединителя"),
 (25,"A","Akademia","Что подготовить перед заказом древесины и соединителей"),(25,"B","Projects","Пергола с летней кухней"),
 (26,"A","Akademia","Почему важно учитывать выбранную отделку при обслуживании дерева"),(26,"B","Motion","Установка деревянной балки крупным планом, без слов"),
 (27,"A","Detail","Сравнение принципа традиционного деревянного соединения и системы RIVON"),(27,"B","Projects","Одна конструкция в трёх цветовых решениях"),
 (28,"A","Akademia","Что учитывать при выборе боковых стен"),(28,"B","Motion","Сборка перголы с переходом от технической схемы к саду"),
 (29,"A","Detail","Как определить необходимый набор соединителей по утверждённому проекту"),(29,"B","Motion","Кинематографическое раскрытие комплекта соединителей и готовой конструкции"),
 (30,"A","Akademia","Из каких категорий материалов складывается бюджет перголы"),(30,"B","Projects","Полностью продуманная зона отдыха на типичном польском участке"),
]
# five pilots from the directive (stage 2) — mapped to plan items where they overlap
PILOTS = ["Три вопроса продавцу древесины", "Обработка древесины до монтажа",
          "Идеальная макросборка тройного соединения", "Защита свежих торцов после распила",
          "Планирование места под стол и стулья"]

now = lambda: dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

def slugify(s):
    tr = str.maketrans("абвгдеёжзийклмнопрстуфхцчшщъыьэюя", "abvgdeezziiklmnoprstufhccss_y_eua")
    s = unicodedata.normalize("NFKD", s.lower().translate(tr))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:70]

def con():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row; return c

def log(c, msg, level="INFO"):
    c.execute("INSERT INTO log VALUES(?,?,?)", (now(), level, msg))

def init(_):
    with con() as c: c.executescript(SCHEMA)
    print("ok", os.path.abspath(DB))

def seed_plan(_):
    with con() as c:
        n = c.execute("SELECT COUNT(*) FROM videos").fetchone()[0]
        for i, (day, slot, pillar, t) in enumerate(PLAN, start=1):
            vid = f"RVN-{i:04d}"; s = slugify(t)
            if c.execute("SELECT 1 FROM videos WHERE slug=?", (s,)).fetchone():
                continue
            note = "PILOT" if t in PILOTS else None
            c.execute("INSERT INTO videos(id,slug,pillar,plan_day,plan_slot,title_ru,stage,created,updated,notes)"
                      " VALUES(?,?,?,?,?,?,?,?,?,?)", (vid, s, pillar, day, slot, t, "IDEA", now(), now(), note))
            c.execute("INSERT INTO history VALUES(?,?,?,?)", (vid, now(), "IDEA", "seeded from 30-day plan"))
        log(c, f"seed-plan: {c.execute('SELECT COUNT(*) FROM videos').fetchone()[0]-n} new topics")
    counts(None)

def counts(_):
    with con() as c:
        rows = c.execute("SELECT pillar, COUNT(*) n FROM videos GROUP BY pillar").fetchall()
        tot = sum(r["n"] for r in rows)
        for r in rows: print(f"{r['pillar']:9s} {r['n']:3d}  {r['n']/tot:5.0%}")

def lst(a):
    q = "SELECT id,plan_day,plan_slot,pillar,stage,score,title_ru,notes FROM videos"
    p = ()
    if a.stage: q += " WHERE stage=?"; p = (a.stage,)
    with con() as c:
        for r in c.execute(q + " ORDER BY id", p):
            print(f"{r['id']} d{r['plan_day'] or '-':>2}{r['plan_slot'] or ''} {r['pillar']:9s} {r['stage']:12s} "
                  f"{r['score'] if r['score'] is not None else '':>3} {r['title_ru']}{'  ['+r['notes']+']' if r['notes'] else ''}")

def nxt(a):
    """Pilots first, then plan order, keeping the rolling 20-video pillar mix close to 30/30/20/20."""
    with con() as c:
        done = [r["pillar"] for r in c.execute(
            "SELECT pillar FROM videos WHERE stage IN ('READY','PUBLISHED') ORDER BY updated DESC LIMIT 20")]
        cand = c.execute("SELECT * FROM videos WHERE stage='IDEA' ORDER BY (notes='PILOT') DESC, plan_day, plan_slot").fetchall()
    picked = []
    for _ in range(a.n):
        if not cand: break
        mix = done + [p["pillar"] for p in picked]
        deficit = {k: v - (mix.count(k) / max(1, len(mix))) for k, v in PILLARS.items()}
        pilots = [r for r in cand if r["notes"] == "PILOT"]
        pool = pilots or cand
        best = max(pool[:6], key=lambda r: deficit[r["pillar"]]) if not pilots else pool[0]
        picked.append(best); cand.remove(best)
    for r in picked: print(r["id"], r["pillar"], r["title_ru"])

def stage(a):
    assert a.stage in STAGES, f"stage must be one of {STAGES}"
    with con() as c:
        r = c.execute("SELECT score FROM videos WHERE id=?", (a.id,)).fetchone()
        if r is None: sys.exit(f"unknown id {a.id}")
        # owner rule 09.12.2026: nothing past the script without the owner's (management's) approval of text + visuals
        gated = STAGES[STAGES.index("STORYBOARD"):STAGES.index("PUBLISHED") + 1]
        if a.stage in gated:
            ok = os.path.exists(os.path.join(os.path.dirname(DB), "IN_PRODUCTION", a.id, "SCRIPT_APPROVED.md"))
            if not ok:
                sys.exit(f"refused: {a.stage} needs IN_PRODUCTION/{a.id}/SCRIPT_APPROVED.md (owner/management approval of script + visuals)")
        if a.stage == "READY":
            qa = c.execute("SELECT total,verdict,reviewer FROM qa WHERE video_id=? ORDER BY ts DESC LIMIT 1", (a.id,)).fetchone()
            if not qa or qa["verdict"] != "READY" or (qa["total"] or 0) < READY_MIN_SCORE:
                sys.exit("refused: READY needs a QA record with verdict READY and total >= 90 from an independent reviewer")
        c.execute("UPDATE videos SET stage=?, updated=? WHERE id=?", (a.stage, now(), a.id))
        c.execute("INSERT INTO history VALUES(?,?,?,?)", (a.id, now(), a.stage, a.note))
    print(a.id, "->", a.stage)

def source(a):
    with con() as c: c.execute("INSERT INTO sources VALUES(?,?,?,?)", (a.id, a.url, a.fact, now()))
    print("ok")

def qa(a):
    s = json.loads(a.scores); tot = int(sum(s.values()))
    with con() as c:
        c.execute("INSERT INTO qa VALUES(?,?,?,?,?,?,?)", (a.id, now(), a.reviewer, json.dumps(s, ensure_ascii=False), tot, a.verdict, a.note))
        c.execute("UPDATE videos SET score=?, updated=? WHERE id=?", (tot, now(), a.id))
    print(a.id, tot, a.verdict)

def render(a):
    with con() as c: c.execute("INSERT INTO renders VALUES(?,?,?,?,?)", (a.id, now(), a.kind, a.minutes, a.runner))
    print("ok")

def spend(a):
    with con() as c: c.execute("INSERT INTO spend VALUES(?,?,?,?,?)", (now(), a.kind, a.amount, a.unit, a.note))
    print("ok")

def lock(a):
    with con() as c:
        r = c.execute("SELECT ts,owner FROM locks WHERE name=?", (a.name,)).fetchone()
        if r and dt.datetime.fromisoformat(r["ts"]) > dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=6):
            sys.exit(f"locked by {r['owner']} since {r['ts']}")
        c.execute("INSERT OR REPLACE INTO locks VALUES(?,?,?)", (a.name, now(), a.owner))
    print("locked", a.name)

def unlock(a):
    with con() as c: c.execute("DELETE FROM locks WHERE name=?", (a.name,))
    print("unlocked", a.name)

def report(a):
    day = a.day or dt.date.today().isoformat()
    with con() as c:
        moved = c.execute("SELECT video_id, stage, note FROM history WHERE ts LIKE ? ORDER BY ts", (day + "%",)).fetchall()
        ready = c.execute("SELECT id,title_ru,score FROM videos WHERE stage='READY'").fetchall()
        rework = c.execute("SELECT id,title_ru,notes FROM videos WHERE stage='REWORK'").fetchall()
        rmin = c.execute("SELECT COALESCE(SUM(minutes),0) FROM renders WHERE ts LIKE ?", (day + "%",)).fetchone()[0]
        sp = c.execute("SELECT kind, SUM(amount), unit FROM spend WHERE ts LIKE ? GROUP BY kind, unit", (day + "%",)).fetchall()
        errs = c.execute("SELECT msg FROM log WHERE ts LIKE ? AND level IN ('WARN','ERROR')", (day + "%",)).fetchall()
    print(f"# Отчёт студии RIVON — {day}\n")
    print(f"- Переходов по стадиям: {len(moved)}")
    for m in moved: print(f"  - {m['video_id']} → {m['stage']}{' — '+m['note'] if m['note'] else ''}")
    print(f"- В резерве READY: {len(ready)} ({', '.join(r['id'] for r in ready) or '—'})")
    print(f"- На доработке: {', '.join(r['id']+' ('+(r['notes'] or '')+')' for r in rework) or '—'}")
    print(f"- Рендер: {rmin:.0f} мин")
    print(f"- Ресурсы: {', '.join(f'{k}: {v:g} {u}' for k, v, u in sp) or '—'}")
    print(f"- Проблемы: {'; '.join(e['msg'] for e in errs) or '—'}")

def main():
    p = argparse.ArgumentParser(); sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("init").set_defaults(f=init)
    sp.add_parser("seed-plan").set_defaults(f=seed_plan)
    sp.add_parser("counts").set_defaults(f=counts)
    x = sp.add_parser("list"); x.add_argument("--stage"); x.set_defaults(f=lst)
    x = sp.add_parser("next"); x.add_argument("--n", type=int, default=2); x.set_defaults(f=nxt)
    x = sp.add_parser("stage"); x.add_argument("id"); x.add_argument("stage"); x.add_argument("--note"); x.set_defaults(f=stage)
    x = sp.add_parser("source"); x.add_argument("id"); x.add_argument("url"); x.add_argument("fact"); x.set_defaults(f=source)
    x = sp.add_parser("qa"); x.add_argument("id"); x.add_argument("reviewer"); x.add_argument("scores"); x.add_argument("verdict"); x.add_argument("--note"); x.set_defaults(f=qa)
    x = sp.add_parser("render"); x.add_argument("id"); x.add_argument("kind"); x.add_argument("minutes", type=float); x.add_argument("--runner"); x.set_defaults(f=render)
    x = sp.add_parser("spend"); x.add_argument("kind"); x.add_argument("amount", type=float); x.add_argument("unit"); x.add_argument("--note"); x.set_defaults(f=spend)
    x = sp.add_parser("lock"); x.add_argument("name"); x.add_argument("--owner", default="session"); x.set_defaults(f=lock)
    x = sp.add_parser("unlock"); x.add_argument("name"); x.set_defaults(f=unlock)
    x = sp.add_parser("report"); x.add_argument("--day"); x.set_defaults(f=report)
    a = p.parse_args(); a.f(a)

if __name__ == "__main__":
    main()
