# Secret Terminal — анімовані стікери для Telegram

Стікери генеруються кодом у формат Telegram `.tgs` (Lottie, 512×512, 60 fps, 3 с, < 64 KB).
Персонаж — лого Secret Terminal, верхній блок якого став «візором» з очима.

![preview](preview/_all-dark.gif)

| Файл | Емодзі | Текст |
|---|---|---|
| `out/hello.tgs` | 👋 | ПРИВЕТ! |
| `out/cool.tgs`  | 🆒 | COOL |
| `out/speed.tgs` | ⚡ | ВЫБИРАЙ СКОРОСТЬ |
| `out/pump.tgs`  | 🚀 | ПАМП |
| `out/dump.tgs`  | 📉 | ДАМП |
| `out/take.tgs`  | 💰 | ТЕЙК! |

## Збірка

```bash
pip install fonttools
python3 generator/build.py            # -> out/*.tgs + out/*.json
cd tools && npm i && node preview.js   # -> preview/*.gif (dark/light фон Telegram)
```

- `generator/lottie.py` — мінімальний конструктор Lottie (тільки shape-шари, які підтримує Telegram).
- `generator/text.py` — перетворює текст (Inter ExtraBold) на вектори: текстові шари Telegram не підтримує.
- `generator/stickers.py` — геометрія лого, обличчя персонажа та анімації кожного стікера.

## Як завантажити в Telegram

1. Напишіть [@Stickers](https://t.me/Stickers) → `/newanimated`.
2. Вкажіть назву паку, надішліть `.tgs` файл як документ і потім емодзі з таблиці.
3. `/publish` → коротке ім'я паку (буде посилання `t.me/addstickers/<ім'я>`).
