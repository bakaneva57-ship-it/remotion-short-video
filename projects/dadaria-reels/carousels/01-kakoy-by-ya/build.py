#!/usr/bin/env python3
"""Карусель «Спросила ИИ, какой бы я была» 1080×1350: HTML-слайды → PNG через Chrome без окна."""
import subprocess, pathlib
D = pathlib.Path(__file__).parent
CH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
Q = [("Если бы я была городом", "Сеул ночью.", "Неон снаружи, всё по таблице внутри."),
     ("Брендом", "Acne Studios.", "Минимализм, но с характером."),
     ("Фильмом", "«Она» (Her).", "Разговоры с ИИ до трёх ночи."),
     ("Профессией", "Продюсер.", "Строит завод, а не стоит у станка."),
     ("Напитком", "Холодный американо.", "Без сахара. И без лишних слов."),
     ("Эпохой", "Y2K.", "Только вместо Nokia — нейросеть."),
     ("Персонажем", "Лисбет Саландер.", "Только добрее и с чёлкой."),
     ("Чего я боюсь", "Что всё это — просто игрушка.", "ИИ, ты жёстко.")]
CSS = """*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;font-family:'Helvetica Neue',Arial;background:#f4f1ee;color:#141414;overflow:hidden}
.u{position:absolute;right:60px;max-width:760px;background:#e9e3dc;border-radius:44px;padding:34px 44px;font-size:44px;line-height:1.25}
.a{position:absolute;left:60px;right:60px;font-size:96px;font-weight:800;letter-spacing:-2px;line-height:1.02}
.s{position:absolute;left:60px;right:60px;font-size:46px;color:#555;line-height:1.3}
.n{position:absolute;left:60px;bottom:56px;font-size:30px;color:#999;letter-spacing:2px}
.ph{position:absolute;inset:0;background:url(dasha.jpg) center 30%/cover}
.g{position:absolute;left:0;right:0;bottom:0;height:62%;background:linear-gradient(transparent,rgba(0,0,0,.82))}
.t{position:absolute;left:60px;right:60px;bottom:110px;color:#fff;font-size:92px;font-weight:800;line-height:1.02;letter-spacing:-2px}
.tb{position:absolute;left:60px;right:60px;bottom:60px;color:#fff;opacity:.8;font-size:34px}"""
def page(body): return f"<html><head><meta charset=utf-8><style>{CSS}</style></head><body>{body}</body></html>"
pages = [page("<div class=ph></div><div class=g></div><div class=t>Спросила ИИ,<br>какой бы я была,<br>если бы…</div><div class=tb>только сухие короткие ответы →</div>")]
pages.append(page("<div class=u style='top:120px'>Рассмотри это фото. Если бы этот человек был городом, брендом, фильмом… Отвечай сухо и коротко.</div>"
                  "<div style='position:absolute;left:60px;top:470px;width:560px;height:700px;border-radius:40px;background:url(dasha.jpg) center/cover'></div><div class=n>01</div>"))
for i, (q, a, s) in enumerate(Q, 2):
    pages.append(page(f"<div class=u style='top:140px'>{q}?</div><div class=a style='top:470px'>{a}</div><div class=s style='top:{700 if len(a)<20 else 820}px'>{s}</div><div style='position:absolute;left:60px;right:60px;bottom:120px;height:420px;border-radius:36px;background:url(dasha.jpg) {["50% 20%","30% 50%","70% 30%","50% 60%","20% 30%","60% 45%","40% 25%","50% 35%"][i-2]}/{150+i*12}%'></div><div class=n>{i:02d}</div>"))
pages.append(page("<div class=a style='top:420px'>Теперь твоя очередь.</div><div class=s style='top:700px'>Закинь своё фото в нейросеть и пришли, что она ответила. Промпт — в комментариях.</div>"))
for i, h in enumerate(pages, 1):
    f = D / f"s{i:02d}.html"; f.write_text(h)
    subprocess.run([CH, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--screenshot={D}/png/{i:02d}.png", "--window-size=1080,1350", f.as_uri()], capture_output=True)
print(len(pages), "слайдов")
