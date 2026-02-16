# 🔗 Smart Link Collector

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.10+-3776ab?logo=python&logoColor=white)](https://python.org)
[![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?logo=telegram&logoColor=white)](https://telegram.org)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-Twilio-25D366?logo=whatsapp&logoColor=white)](https://twilio.com)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**🇬🇧 English** | [🇷🇺 Русский](#-russian-version)

</div>

---

## The Problem

You're researching a major purchase — a car, apartment, or laptop. You open 20 tabs, compare specs, forget which site had the best price. Sound familiar?

**Smart Link Collector** solves this. Send any product link to the bot, and it:

- 🤖 **Analyzes** the page with AI (Claude)
- 🏷️ **Extracts** all specs automatically
- 📊 **Organizes** everything in a Google Sheet
- 🔄 **Detects** duplicates

No more spreadsheet hell. No more copy-pasting.

---

## Real Examples

### 🚗 Car Shopping

You're comparing BMW X5 from different dealers:

```
You: https://autotrader.com/cars/bmw-x5-2024-denver
You: https://cargurus.com/Cars/bmw-x5-40i
You: https://cars.com/vehicledetail/bmw-x5-xdrive

Bot: 🔗 Found 3 links. Process all?

[2 minutes later]

Bot: ✅ Done! Added 3 cars to "Cars" sheet
```

**Your Google Sheet (auto-created):**

| Brand | Model | Year | Price | Engine | Mileage | Dealer | City | Link |
|-------|-------|------|-------|--------|---------|--------|------|------|
| BMW | X5 40i | 2024 | $62,500 | 3.0L Turbo | 8,200 | Mile High Motors | Denver | [→](https://) |
| BMW | X5 40i | 2024 | $64,900 | 3.0L Turbo | 5,100 | Premier Auto | Austin | [→](https://) |
| BMW | X5 M50i | 2024 | $78,000 | 4.4L V8 | 3,400 | Luxury Cars LA | Los Angeles | [→](https://) |

Now you can sort by price, filter by mileage, share with your spouse.

---

### 🏠 Apartment Hunting

```
You: [forwards 5 Zillow links from group chat]

Bot: 📊 Batch complete!
     ✅ Added: 4
     🔄 Duplicate: 1 (already saved last week)
```

| Address | Beds | Baths | Sqft | Price | Pet Policy | Parking | Link |
|---------|------|-------|------|-------|------------|---------|------|
| 123 Main St #4B | 2 | 1 | 850 | $2,400/mo | Cats OK | Street | [→](https://) |
| 456 Oak Ave | 2 | 2 | 1,100 | $2,800/mo | No pets | Garage | [→](https://) |

---

### 💻 Tech Research

```
You: Comparing these monitors for work:
     https://amazon.com/dp/B08...
     https://bestbuy.com/site/lg-27...
     https://newegg.com/samsung-odyssey...
```

| Brand | Model | Size | Resolution | Panel | Price | Rating |
|-------|-------|------|------------|-------|-------|--------|
| Dell | U2723QE | 27" | 4K | IPS | $579 | 4.7 |
| LG | 27UP850 | 27" | 4K | IPS | $449 | 4.5 |
| Samsung | Odyssey G7 | 27" | 1440p | VA | $549 | 4.6 |

---

## Quick Start

```bash
# Clone
git clone https://github.com/CreatmanCEO/smart-link-collector.git
cd smart-link-collector

# Setup
python -m venv .venv && source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt

# Configure (see Setup Guide below)
cp .env.example .env
nano .env

# Run
python bot.py
```

---

## Setup Guide

<details>
<summary><b>1. Telegram Bot</b> (2 min)</summary>

1. Open [@BotFather](https://t.me/BotFather) in Telegram
2. Send `/newbot`, follow prompts
3. Copy token → paste in `.env` as `BOT_TOKEN`

</details>

<details>
<summary><b>2. Google Sheets API</b> (5 min)</summary>

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create project → Enable "Google Sheets API"
3. Create Service Account → Download JSON key
4. Rename to `credentials.json`, put in bot folder
5. Create a Google Sheet, copy ID from URL
6. **Share the sheet** with the service account email (Editor access)

</details>

<details>
<summary><b>3. Claude Code CLI</b> (2 min)</summary>

```bash
npm install -g @anthropic-ai/claude-code
claude login
```

</details>

<details>
<summary><b>4. WhatsApp (Optional)</b></summary>

Uses Twilio. Set `BOT_PLATFORM=whatsapp` or `both` in `.env`.

See [Twilio WhatsApp Quickstart](https://www.twilio.com/docs/whatsapp/quickstart)

</details>

---

## Configuration

```env
BOT_PLATFORM=telegram          # telegram | whatsapp | both
BOT_TOKEN=your_telegram_token
GOOGLE_SHEET_ID=your_sheet_id
CREDENTIALS_PATH=credentials.json
```

---

## Deployment

```bash
# systemd service
sudo nano /etc/systemd/system/link-collector.service
```

```ini
[Unit]
Description=Smart Link Collector
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/home/youruser/smart-link-collector
ExecStart=/home/youruser/smart-link-collector/.venv/bin/python bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable --now link-collector
```

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Sheets error | Check `credentials.json` path, verify sheet is shared |
| Claude not found | Run `claude login` |
| Bot silent | Verify `BOT_TOKEN` |
| Rate limited | Bot auto-handles with 5-10s delays |

---

<br><br>

---

# 🇷🇺 Russian Version

<div align="center">

[🇬🇧 English](#-smart-link-collector) | **🇷🇺 Русский**

</div>

---

## Проблема

Выбираете крупную покупку — машину, квартиру, технику. Открыли 20 вкладок, сравниваете характеристики, забыли где была лучшая цена. Знакомо?

**Smart Link Collector** решает это. Отправьте ссылку боту, и он:

- 🤖 **Анализирует** страницу через AI (Claude)
- 🏷️ **Извлекает** все характеристики автоматически
- 📊 **Организует** всё в Google Таблице
- 🔄 **Находит** дубликаты

Никакого ада с таблицами. Никакого копипаста.

---

## Реальные примеры

### 🚗 Выбор машины

Сравниваете BMW X5 у разных дилеров:

```
Вы: https://auto.ru/cars/used/sale/bmw/x5/123456
Вы: https://drom.ru/auto/bmw/x5/456789
Вы: https://avito.ru/moskva/avtomobili/bmw_x5_2024

Бот: 🔗 Найдено 3 ссылки. Обработать?

[через 2 минуты]

Бот: ✅ Готово! Добавлено 3 машины в лист "Cars"
```

**Ваша таблица (создаётся автоматически):**

| Марка | Модель | Год | Цена | Двигатель | Пробег | Продавец | Город | Ссылка |
|-------|--------|-----|------|-----------|--------|----------|-------|--------|
| BMW | X5 40i | 2024 | 9 200 000 ₽ | 3.0L | 12 000 | АвтоМир | Москва | [→](https://) |
| BMW | X5 40d | 2023 | 8 500 000 ₽ | 3.0L Diesel | 25 000 | Частник | СПб | [→](https://) |
| BMW | X5 M50i | 2024 | 14 500 000 ₽ | 4.4L V8 | 5 000 | BMW Premium | Москва | [→](https://) |

Теперь можно сортировать по цене, фильтровать по пробегу, скинуть жене.

---

### 🏠 Поиск квартиры

```
Вы: [пересылаете 5 ссылок с ЦИАН из чата с риелтором]

Бот: 📊 Обработка завершена!
     ✅ Добавлено: 4
     🔄 Дубликат: 1 (уже сохранено на прошлой неделе)
```

| Адрес | Комнат | Площадь | Этаж | Цена | Метро | Ссылка |
|-------|--------|---------|------|------|-------|--------|
| ул. Ленина 15, кв 42 | 2 | 54 м² | 7/12 | 12 500 000 ₽ | Парк Культуры | [→](https://) |
| Кутузовский пр. 30 | 3 | 78 м² | 15/25 | 28 000 000 ₽ | Кутузовская | [→](https://) |

---

### 💻 Выбор техники

```
Вы: Сравниваю мониторы для работы:
    https://dns-shop.ru/product/...
    https://mvideo.ru/products/...
    https://citilink.ru/product/...
```

| Бренд | Модель | Диагональ | Разрешение | Матрица | Цена |
|-------|--------|-----------|------------|---------|------|
| Dell | U2723QE | 27" | 4K | IPS | 52 990 ₽ |
| LG | 27UP850 | 27" | 4K | IPS | 41 990 ₽ |
| Samsung | Odyssey G7 | 27" | 1440p | VA | 47 990 ₽ |

---

## Быстрый старт

```bash
# Клонировать
git clone https://github.com/CreatmanCEO/smart-link-collector.git
cd smart-link-collector

# Настроить окружение
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Конфигурация (см. ниже)
cp .env.example .env
nano .env

# Запуск
python bot.py
```

---

## Настройка

<details>
<summary><b>1. Telegram бот</b> (2 мин)</summary>

1. Откройте [@BotFather](https://t.me/BotFather)
2. Отправьте `/newbot`, следуйте инструкциям
3. Скопируйте токен → вставьте в `.env` как `BOT_TOKEN`

</details>

<details>
<summary><b>2. Google Sheets API</b> (5 мин)</summary>

1. Откройте [Google Cloud Console](https://console.cloud.google.com/)
2. Создайте проект → Включите "Google Sheets API"
3. Создайте Service Account → Скачайте JSON ключ
4. Переименуйте в `credentials.json`, положите в папку бота
5. Создайте Google Таблицу, скопируйте ID из URL
6. **Поделитесь таблицей** с email сервисного аккаунта (права Редактора)

</details>

<details>
<summary><b>3. Claude Code CLI</b> (2 мин)</summary>

```bash
npm install -g @anthropic-ai/claude-code
claude login
```

</details>

<details>
<summary><b>4. WhatsApp (опционально)</b></summary>

Используется Twilio. Установите `BOT_PLATFORM=whatsapp` или `both` в `.env`.

</details>

---

## Решение проблем

| Проблема | Решение |
|----------|---------|
| Ошибка Sheets | Проверьте путь к `credentials.json` и доступ к таблице |
| Claude not found | Выполните `claude login` |
| Бот молчит | Проверьте `BOT_TOKEN` |
| Rate limit сайтов | Бот автоматически делает паузы 5-10 сек |

---

<div align="center">

**Made with ❤️ by [CREATMAN](https://github.com/CreatmanCEO)**

</div>
