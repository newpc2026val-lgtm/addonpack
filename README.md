# 🧟 Z-Virus: Dead Silence

**Zombie Apocalypse & Realistic Survival Modpack для Minecraft Bedrock Edition**

> | Перекладено @CubeCraftStudio

---

## 📋 Про збірку

Повна збірка аддонів для Minecraft Bedrock Edition з фокусом на зомбі-апокаліпсис та реалістичне виживання.

**Цільова версія:** 1.26.30  
**Мінімальна сумісність:** 1.21.113

---

## 🧩 Модулі збірки

| # | Модуль | Опис |
|---|--------|------|
| 1 | **Ядро** | Utility Tools, Aether Moa, Cave Dweller, Dynamic Light, Item Physics, NatureCraft, Smooth Craft та ін. |
| 2 | **Економіка** | Overhauled Villages, Overhauled Farming & Food |
| 3 | **Генерація світу** | Basic Structure Generation, Rotten Lands, More Events, Medieval Structures |
| 4 | **Зарослі міста** | Ranzie's Overgrown Cities |
| 5 | **Промисловість** | Factory, Minecarts |
| 6 | **Атмосфера** | Immersive Ambient Sounds, Seasons |
| 7 | **Медицина** | DyingDayZ Reborn (їжа, медикаменти, анімації) |
| 8 | **Візуали** | Realistic Rain, Shaders, GUI (Subpacks) |
| 9 | **Незалежні** | Water & Temperature, East Asia Conflict, Animation Vietnam |

---

## 🚀 Встановлення

### Автоматичне (Windows)

1. Завантажте `updater_ui.py`
2. Запустіть подвійним кліком
3. Натисніть **"Оновити збірку"**

### Ручне

1. Завантажте `.mctemplate` файл з [Releases](../../releases)
2. Скопіюйте в папку:
   ```
   %APPDATA%\Minecraft Bedrock\Users\{ваш_id}\games\com.mojang\world_templates
   ```
3. Запустіть Minecraft Bedrock Edition

---

## 📁 Структура

```
Z-Virus_Dead_Silence/
├── behavior_packs/
│   ├── 01_Core_BP/          # Ядро збірки
│   ├── 02_Economy_BP/       # Економіка
│   ├── 03_WorldGen_BP/      # Генерація світу
│   ├── 04_Cities_BP/        # Зарослі міста
│   ├── 05_Industry_BP/      # Промисловість
│   ├── 06_Atmosphere_BP/    # Атмосфера
│   ├── 07_Medical_BP/       # Медицина
│   ├── 08_Visuals_BP/       # Візуали
│   └── 09_Independent_BP/   # Незалежні
├── resource_packs/
│   ├── 01_Core_RP/
│   ├── ... (відповідники)
│   └── 09_Independent_RP/
├── texts/
│   ├── languages.json
│   ├── en_US.lang
│   └── uk_UA.lang
├── level.dat
├── levelname.txt
├── world_icon.jpeg
└── version.json
```

---

## 🔧 Збірка з джерел

```bash
# Завантажити всі аддони
python3 download_addons.py

# Створити .mctemplate
cd Z-Virus_Dead_Silence
# (додайте level.dat з MediaFire шаблону)
zip -r ../Z-Virus_Dead_Silence.mctemplate .
```

---

## 📜 Ліцензія

Збірка створена для некомерційного використання.  
Всі аддони належать їх оригінальним авторам.  
Переклад та інтеграція: @CubeCraftStudio
