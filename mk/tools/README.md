# Конвеєр монтажу «Містер Кейс»

Робочий конвеєр ролика 9:16 (1080×1920, 30 fps): сцени — HTML/CSS/GSAP, які покадрово знімає Chromium. Поверх них аватар з прозорим фоном, нарізаний із кліпів рухів. Далі голос, музика, звуки, ефекти, обкладинка й аркуші для ОТК.

Код лежить тут, у `fs7-media/mk/tools`. Медіа (кадри рухів, фони, іконки, ефекти) лежать на Маку в `~/Desktop/ШІ-фабрика/09 Конвеєр` і в репозиторій не потрапляють.

## Ролик з нуля однією командою

```bash
python3 mk/tools/mk.py demo
```

Команда збирає з нуля ролик-приклад (ролик 30 «Бот відбирає гарячих клієнтів», папка `examples/v34`). Готовий файл з'явиться в `$MK_WORK/demo_v34/out/demo_v34.mp4`, поруч обкладинка й аркуші для ОТК. Так перевіряють, що конвеєр на машині працює повністю.

Перед першим запуском один раз виконай setup (нижче).

## Один раз на машині: setup

1. Скопіюй з Мака папку `~/Desktop/ШІ-фабрика/09 Конвеєр` на машину, де працює конвеєр. В автозадачі це робиться через `device_stage_files`, у чаті — через міст до Мака.
2. Запусти:
```bash
export MK_WORK=/home/claude/mkwork            # тут живуть папки роликів (за замовчуванням)
export MK_ASSETS=$MK_WORK/assets              # тут медіа (за замовчуванням)
python3 mk/tools/mk.py setup --from "/шлях/до/09 Конвеєр"
```
Setup ставить Python-пакети (playwright + chromium, faster-whisper, opencv, pillow, numpy). Потім копіює `el/`, `bg/`, `clips_src/` і розпаковує `fr_webm/*.webm` у кадри `assets/fr/<рух>/0000.png…`. Повторний запуск пропускає вже розпаковані рухи; `--force` перепаковує їх заново.

## Новий ролик (робочий цикл)

```bash
python3 mk/tools/mk.py usage                                  # 1. які рухи найрідші
python3 mk/tools/mk.py new v35 --voice raw.mp3 --like v34     # 2. папка + голос (тиша прибрана, ×1,12) + таймінги слів Whisper
#    3. відредагуй у $MK_WORK/v35: timing.json, scenes.html, cap.js, js_mid.txt, js_render.txt, sfx_events.py, fx.json, bg.json
python3 mk/tools/mk.py shots v35 2.0 5.5 9.3                  # 4. ключові кадри -> v35/sheet.jpg (подивитись очима)
python3 mk/tools/mk.py check v35                              # 5. перевірка рухів
python3 mk/tools/mk.py build v35 --out mk31_v1                # 6. рендер + звук + ефекти + обкладинка -> v35/out/
```
`build --only 6` перерендерить тільки сцену 6, решта збирається з готових.

## Файли ролика

| Файл | Що в ньому |
|---|---|
| `timing.json` | `{"L":[початки сцен], "END": кінець}`. Сцена N триває від L[N] до L[N+1]. |
| `scenes.html` | Розмітка сцен `<div class="sc" id="sN">`. Фони беруться з `bg/`. |
| `cap.js` | Один рядок: `const CAP=[[час,"підпис з <b>акцентом</b>"],…];const CS=[[від,до,"рух",старт_у_кліпі,850,760],…];` |
| `js_mid.txt` | Дані й побудова елементів сцен, GSAP-таймлайн `TL` (SplitText-титри). |
| `js_render.txt` | `render(t)`: анімація кожної сцени в момент t. Наприкінці `window.renderA`. |
| `sfx_events.py` | Блок `# events` зі звуками: `add(pop_(),t,гучність)` тощо. Музика генерується сама. |
| `fx.json` | Ефекти поверх відео (режим screen): `[{"file":"fx3/….mp4","at":11.5,"len":1.6,"fade":0.6}]`. Кільце-підпис на 0,3 с додається завжди. |
| `bg.json` | Фони сцен з `assets/el/bg3`: `{"city.jpg":"bg3/city_skyline_from_luxury_pen_2.jpg"}`. |

Голос: `new --voice` або `mk.py voice v35 raw.mp3`. Після обробки маємо `voice.mp3` і `voice.stt.json` (час кожного слова). Темп (з 04.01, формат alex.proreels): паузи між фразами `MK_GAP` (типово 0,07 с) і прискорення `MK_ATEMPO` (типово 1,1; 1,2, якщо в ElevenLabs Speed 1.0). Ціль ≈6,5–7 складів/с разом із паузами.

## Рухи аватара (`assets/fr`)

- `CS`: `[від, до, "рух", старт_у_кліпі_с, 850, 760]`. 850 — центр по X, 760 — висота.
- Дозволені діапазони кожного руху описані в `lib/good.json`. Перевіряє їх `lib/validate_cs.py`: неправильні діапазони, змішаний стан кейса (у руці / на підлозі), рух `m_*` довший за 4,96 с.
- Рухи `m_*` (ElevenLabs) мають 120 кадрів, решта (Flow) — 190.
- Каталог рухів і правила вибору: `ШІ-фабрика/06 База знань/05 Каталог рухів.md`, цикл покращень — `08 Цикл покращень.md`.
- Рух бери за змістом фрази, з найрідших (`mk.py usage`). Один рух — не більше одного разу на ролик. Фінал розіграшу чергуй.

Як додати новий рух з Flow:
1. Згенеруй рух. Стартовий кадр — `mk/src/start_flat.png`: це наш кадр з пласким кейсом, тому кейс збігатиметься з рештою.
2. Поклади зелене відео 720×1280 у `assets/clips_src/<назва>.mp4`.
3. Виріж аватара: `MK_ASSETS=… python3 mk/tools/lib/key.py <назва>`.
4. Якщо в кліпі вузький (боковий) кейс: `python3 mk/tools/lib/fix_case.py <назва>`.
5. Допиши діапазон у `lib/good.json`.
6. Для складу запакуй у webm з альфою:
   `ffmpeg -framerate 24 -i fr/<назва>/%04d.png -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 18 <назва>.webm`
   і поклади в `09 Конвеєр/fr_webm`.

## Структура

```
mk/tools/
  mk.py               оркестратор (setup / demo / new / voice / shots / check / build / usage)
  template/           head.html, mid.html, js_pre.txt, live_bg.js, render.py, shots.py, stt.py, sfx_template.py, gsap
  examples/v34/       повний приклад ролика (сцени, підписи, рухи, звуки, ефекти, голос)
  lib/                key.py, fix_case.py, good.json, validate_cs.py, motion_usage.py, mkfx3.py
  lib/legacy/         старі скрипти з чату (rerender.sh, fxmix.sh, renderall.sh) — для довідки
```

## Після build (ОТК, вручну або автозадачею)

Перевір `out/qc_all.jpg` (кадр щосекунди) і `out/qc_hero.jpg` (руки й кейс крупно). Звук розпізнай Whisper-ом і переконайся, що українська чиста. Чек-лист ОТК — у `claude/zavod-skhema.md`.

Публікація (GitHub raw → Metricool), Telegram-пост і копія на Desktop робляться окремими кроками цеху, mk.py їх не виконує.

## Залежності

ffmpeg (з libvpx-vp9 і libx264), Python 3.10+, playwright + chromium, faster-whisper (модель small), numpy, pillow, opencv. GSAP 3 + SplitText лежать у `template/` (стандартна безкоштовна ліцензія GSAP).
