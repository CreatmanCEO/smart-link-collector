# 🔗 Smart Link Collector

<div align="center">

**Turn any product link into organized data — automatically!**

[![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://telegram.org)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-Twilio-25D366?style=for-the-badge&logo=whatsapp&logoColor=white)](https://twilio.com)
[![Claude AI](https://img.shields.io/badge/Claude-AI%20Powered-FF6B35?style=for-the-badge)](https://anthropic.com)

[🇬🇧 English](#-quick-start) • [🇷🇺 Русский](#-быстрый-старт)

<img src="https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExcWFxYmZqbXB6dHp6YnB3NnB6Z3h5MWJ6cXR4dzFxcWF4bjFxcWF4biZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/3oKIPEqDGUULpEU0aQ/giphy.gif" width="300">

</div>

---

## ✨ What is this?

**Smart Link Collector** is an AI-powered bot that:

1. 📱 **Receives** product links via Telegram or WhatsApp
2. 🤖 **Analyzes** them using Claude AI
3. 📊 **Organizes** everything in Google Sheets automatically

**Perfect for:**
- 🛒 Online shopping research
- 🚗 Comparing cars from different dealers
- 🏠 Apartment hunting
- 📦 Tracking products across marketplaces
- 💼 Business inventory management

---

## 🎬 How it works

```
You: Send a link to any product
         ↓
🤖 AI: Analyzes the page, extracts all info
         ↓
📊 Bot: Creates category, adds to Google Sheets
         ↓
You: Everything organized automatically! 🎉
```

---

## 📸 Examples

### Example 1: Single Link
```
You: https://amazon.com/dp/B09V3KXJPB

Bot: ✅ Product added!
     📁 Category: Electronics
     📦 Name: Sony WH-1000XM5 Headphones
     📊 Fields: 8
```

### Example 2: Batch Processing
```
You: Check out these cars:
     https://cars.com/listing/123
     https://autotrader.com/car/456
     https://cargurus.com/Cars/789

Bot: 🔗 Found 3 links
     Process all automatically?
     ➕ Process All | ❌ Cancel

[You click "Process All"]

Bot: 📥 Batch Processing
     Progress: 3/3
     ✅ Success: 3
     🔄 Duplicates: 0
     ❌ Errors: 0
```

### Example 3: Your Google Sheet (auto-generated)

| Brand | Model | Year | Price | Engine | Mileage | Seller | Link |
|-------|-------|------|-------|--------|---------|--------|------|
| BMW | X5 | 2024 | $65,000 | 3.0L | 12,000 | AutoMax | [link] |
| Mercedes | GLE | 2023 | $72,000 | 2.0L | 8,500 | CarHub | [link] |
| Audi | Q7 | 2024 | $68,500 | 3.0L | 5,200 | DriveNow | [link] |

---

## 🚀 Quick Start

### What you'll need (5 minutes setup)

| Component | What it's for |
|-----------|--------------|
| 🐍 Python 3.10+ | Running the bot |
| 🤖 Claude Code CLI | AI analysis |
| 📱 Telegram Bot Token | Telegram integration |
| 📊 Google Sheets API | Data storage |
| 💬 Twilio Account | WhatsApp (optional) |

---

### Step 1: Download & Install

```bash
# Clone the repository
git clone https://github.com/creatman/smart-link-collector.git
cd smart-link-collector

# Create virtual environment
python -m venv .venv

# Activate it
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

### Step 2: Create Telegram Bot 🤖

> **Time needed:** 2 minutes

1. Open Telegram, find **[@BotFather](https://t.me/BotFather)**
2. Send `/newbot`
3. Choose a name: `My Link Collector`
4. Choose a username: `my_link_collector_bot`
5. **Copy the token** — looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`

<details>
<summary>📸 Click to see screenshot</summary>

```
BotFather: Done! Congratulations on your new bot.

           Use this token to access the HTTP API:
           123456789:ABCdefGHIjklMNOpqrsTUVwxyz

           Keep your token secure and store it safely!
```

</details>

---

### Step 3: Setup Google Sheets 📊

> **Time needed:** 5 minutes

#### 3.1 Create Google Cloud Project

1. Go to [console.cloud.google.com](https://console.cloud.google.com/)
2. Click **"Select Project"** → **"New Project"**
3. Name it: `link-collector`
4. Click **Create**

#### 3.2 Enable Google Sheets API

1. Go to **APIs & Services** → **Library**
2. Search for **"Google Sheets API"**
3. Click **Enable** ✅

#### 3.3 Create Service Account

1. Go to **APIs & Services** → **Credentials**
2. Click **"Create Credentials"** → **"Service Account"**
3. Fill in:
   - Name: `sheets-bot`
   - Click **"Create and Continue"**
   - Skip the optional steps
   - Click **"Done"**

#### 3.4 Download Credentials JSON

1. Click on your service account (`sheets-bot@...`)
2. Go to **"Keys"** tab
3. Click **"Add Key"** → **"Create new key"**
4. Choose **JSON** format
5. **Download** and rename to `credentials.json`
6. **Move** to the bot folder

<details>
<summary>🔍 What's inside credentials.json?</summary>

```json
{
  "type": "service_account",
  "project_id": "link-collector",
  "client_email": "sheets-bot@link-collector.iam.gserviceaccount.com",
  ...
}
```

The `client_email` is important — you'll need it next!

</details>

#### 3.5 Create Your Spreadsheet

1. Go to [sheets.google.com](https://sheets.google.com/)
2. Create a **new blank spreadsheet**
3. Name it: `Link Collection`
4. Copy the **Spreadsheet ID** from URL:

```
https://docs.google.com/spreadsheets/d/COPY_THIS_PART/edit
                                       ^^^^^^^^^^^^^^
```

#### 3.6 Share with Service Account ⚠️ Important!

1. Click **"Share"** button
2. Paste the `client_email` from credentials.json
3. Give **"Editor"** access
4. Uncheck "Notify people"
5. Click **Share**

---

### Step 4: Install Claude Code CLI 🧠

```bash
# Install globally
npm install -g @anthropic-ai/claude-code

# Login (opens browser)
claude login
```

<details>
<summary>❓ Don't have Node.js?</summary>

Download from [nodejs.org](https://nodejs.org/) (LTS version)

</details>

---

### Step 5: Configure Environment

Create `.env` file in the bot folder:

```env
# Platform: telegram, whatsapp, or both
BOT_PLATFORM=telegram

# Telegram
BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz

# Google Sheets
GOOGLE_SHEET_ID=your_spreadsheet_id_here
CREDENTIALS_PATH=credentials.json

# Your Telegram ID (get from @userinfobot)
ADMIN_USER_ID=123456789
```

---

### Step 6: Run! 🎉

```bash
python bot.py
```

You should see:
```
============================================================
🔗 Smart Link Collector Bot v2.0
📱 Platform: telegram
============================================================
✅ [Sheets] Connected to Google Sheets
🚀 [Telegram] Starting bot...
```

**Now send a link to your bot!**

---

## 💬 WhatsApp Setup (Optional)

Want WhatsApp instead of (or alongside) Telegram? Here's how:

### Step 1: Create Twilio Account

1. Go to [twilio.com](https://www.twilio.com/try-twilio)
2. Sign up for free account
3. Verify your phone number

### Step 2: Enable WhatsApp Sandbox

1. Go to **Console** → **Messaging** → **Try it out** → **Send a WhatsApp message**
2. Follow instructions to join sandbox
3. Note your **Twilio WhatsApp number** (e.g., `whatsapp:+14155238886`)

### Step 3: Get API Credentials

1. Go to **Console** → **Account** → **API keys & tokens**
2. Copy:
   - **Account SID**: `ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`
   - **Auth Token**: `your_auth_token_here`

### Step 4: Configure Webhook

1. Go to **Messaging** → **Settings** → **WhatsApp sandbox settings**
2. Set webhook URL: `https://your-server.com/webhook/whatsapp`

> 💡 For local testing, use [ngrok](https://ngrok.com/): `ngrok http 5000`

### Step 5: Update .env

```env
BOT_PLATFORM=whatsapp
# or BOT_PLATFORM=both for Telegram + WhatsApp

# WhatsApp / Twilio
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
WHATSAPP_WEBHOOK_PORT=5000
```

### Step 6: Install Flask

```bash
pip install flask twilio
```

### Step 7: Run!

```bash
python bot.py
```

---

## 🛠️ Configuration

Fine-tune in `.env` or directly in `bot.py`:

| Setting | Default | Description |
|---------|---------|-------------|
| `CLAUDE_TIMEOUT` | 120 | AI analysis timeout (seconds) |
| `RATE_LIMIT_MIN_DELAY` | 5 | Min pause between requests |
| `RATE_LIMIT_MAX_DELAY` | 10 | Max pause between requests |
| `MESSAGE_GROUPING_TIMEOUT` | 2.5 | Time to wait for batch links |

---

## 🚀 Deployment (Linux Server)

### Using systemd

```bash
sudo nano /etc/systemd/system/link-collector.service
```

```ini
[Unit]
Description=Smart Link Collector Bot
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/home/your_username/smart-link-collector
Environment="PATH=/home/your_username/smart-link-collector/.venv/bin"
ExecStart=/home/your_username/smart-link-collector/.venv/bin/python bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable link-collector
sudo systemctl start link-collector
sudo systemctl status link-collector
```

---

## 🤔 FAQ

<details>
<summary><b>Q: What sites does it support?</b></summary>

**A:** Any site with product information! The AI analyzes page content, so it works with:
- Amazon, eBay, AliExpress
- Car sites: AutoTrader, Cars.com, CarGurus
- Real estate: Zillow, Redfin, Realtor
- Any marketplace or shop with product pages

</details>

<details>
<summary><b>Q: Is there a limit on links?</b></summary>

**A:** No hard limit, but:
- Claude API has usage limits (free tier available)
- Some sites may rate-limit after many requests
- Bot automatically adds delays to avoid blocks

</details>

<details>
<summary><b>Q: Can I customize categories?</b></summary>

**A:** Categories are auto-detected by AI based on product type. The bot creates appropriate columns for each category automatically.

</details>

<details>
<summary><b>Q: WhatsApp buttons don't work?</b></summary>

**A:** WhatsApp doesn't support inline buttons like Telegram. Instead, reply with a number (1 or 2) to select an option.

</details>

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| `❌ [Sheets] Initialization failed` | Check credentials.json path and spreadsheet sharing |
| `Claude not found` | Run `claude login` to authenticate |
| `Timeout` errors | Increase `CLAUDE_TIMEOUT` in settings |
| Bot doesn't respond | Check `BOT_TOKEN` is correct |
| WhatsApp not receiving | Verify webhook URL and Twilio sandbox setup |

---

## 📁 Project Structure

```
smart-link-collector/
├── 📄 bot.py              # Main bot code
├── 📄 requirements.txt    # Python dependencies
├── 📄 .env.example        # Environment template
├── 📄 .gitignore          # Git ignore rules
├── 🔒 credentials.json    # Google API (don't commit!)
└── 🔒 .env                # Your secrets (don't commit!)
```

---

## 🤝 Contributing

PRs welcome! For major changes, open an issue first.

---

## 📜 License

MIT License — do whatever you want! 🎉

---

<div align="center">

**Made with ❤️ by [CREATMAN](https://github.com/creatman)**

⭐ Star this repo if it helped you!

</div>

---
---

# 🇷🇺 Русская версия

---

## ✨ Что это?

**Smart Link Collector** — AI-бот, который:

1. 📱 **Получает** ссылки на товары через Telegram или WhatsApp
2. 🤖 **Анализирует** их с помощью Claude AI
3. 📊 **Организует** всё в Google Sheets автоматически

**Идеально для:**
- 🛒 Сравнения товаров при онлайн-шоппинге
- 🚗 Поиска и сравнения автомобилей
- 🏠 Подбора квартир
- 📦 Отслеживания товаров на разных площадках
- 💼 Ведения бизнес-каталогов

---

## 🎬 Как это работает

```
Вы: Отправляете ссылку на любой товар
         ↓
🤖 AI: Анализирует страницу, извлекает данные
         ↓
📊 Бот: Создаёт категорию, добавляет в таблицу
         ↓
Вы: Всё организовано автоматически! 🎉
```

---

## 📸 Примеры использования

### Пример 1: Одна ссылка
```
Вы: https://auto.ru/cars/new/sale/bmw/x5/1234567

Бот: ✅ Товар добавлен!
     📁 Категория: Cars
     📦 Название: BMW X5 40i xDrive
     📊 Полей: 10
```

### Пример 2: Пакетная обработка
```
Вы: Посмотри эти машины:
    https://auto.ru/cars/1234
    https://drom.ru/auto/5678
    https://avito.ru/auto/9012

Бот: 🔗 Найдено 3 ссылки
     Обработать все автоматически?
     ➕ Обработать | ❌ Отмена

[Нажимаете "Обработать"]

Бот: 📊 Отчёт
     Всего: 3
     ✅ Добавлено: 3
     🔄 Дубликаты: 0
     ❌ Ошибки: 0
```

### Пример 3: Ваша Google Таблица (создаётся автоматически)

| Марка | Модель | Год | Цена | Двигатель | Пробег | Продавец | Ссылка |
|-------|--------|-----|------|-----------|--------|----------|--------|
| BMW | X5 | 2024 | 9 500 000 ₽ | 3.0L 40i | 12 000 | АвтоМакс | [link] |
| Mercedes | GLE | 2023 | 11 200 000 ₽ | 2.0L | 8 500 | КарХаб | [link] |

---

## 🚀 Быстрый старт

### Что понадобится (5 минут на настройку)

| Компонент | Для чего |
|-----------|----------|
| 🐍 Python 3.10+ | Запуск бота |
| 🤖 Claude Code CLI | AI-анализ |
| 📱 Telegram Bot Token | Telegram |
| 📊 Google Sheets API | Хранение данных |
| 💬 Twilio (опционально) | WhatsApp |

---

### Шаг 1: Скачивание и установка

```bash
# Клонируем репозиторий
git clone https://github.com/creatman/smart-link-collector.git
cd smart-link-collector

# Создаём виртуальное окружение
python -m venv .venv

# Активируем
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Устанавливаем зависимости
pip install -r requirements.txt
```

---

### Шаг 2: Создание Telegram бота 🤖

> **Время:** 2 минуты

1. Откройте Telegram, найдите **[@BotFather](https://t.me/BotFather)**
2. Отправьте `/newbot`
3. Придумайте имя: `Мой Коллектор Ссылок`
4. Придумайте username: `my_link_collector_bot`
5. **Скопируйте токен**: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`

---

### Шаг 3: Настройка Google Sheets 📊

> **Время:** 5 минут

#### 3.1 Создание проекта Google Cloud

1. Откройте [console.cloud.google.com](https://console.cloud.google.com/)
2. Нажмите **"Выбрать проект"** → **"Новый проект"**
3. Название: `link-collector`
4. Нажмите **Создать**

#### 3.2 Включение Google Sheets API

1. Перейдите в **APIs & Services** → **Library**
2. Найдите **"Google Sheets API"**
3. Нажмите **Enable** ✅

#### 3.3 Создание Service Account

1. Перейдите в **APIs & Services** → **Credentials**
2. Нажмите **"Create Credentials"** → **"Service Account"**
3. Заполните:
   - Name: `sheets-bot`
   - Нажмите **"Create and Continue"**
   - Пропустите необязательные шаги
   - Нажмите **"Done"**

#### 3.4 Скачивание credentials.json

1. Нажмите на созданный аккаунт (`sheets-bot@...`)
2. Перейдите на вкладку **"Keys"**
3. Нажмите **"Add Key"** → **"Create new key"**
4. Выберите формат **JSON**
5. **Скачайте** и переименуйте в `credentials.json`
6. **Переместите** в папку с ботом

<details>
<summary>🔍 Что внутри credentials.json?</summary>

```json
{
  "type": "service_account",
  "project_id": "link-collector",
  "client_email": "sheets-bot@link-collector.iam.gserviceaccount.com",
  ...
}
```

`client_email` понадобится на следующем шаге!

</details>

#### 3.5 Создание таблицы

1. Откройте [sheets.google.com](https://sheets.google.com/)
2. Создайте **новую таблицу**
3. Назовите: `Коллекция ссылок`
4. Скопируйте **ID таблицы** из URL:

```
https://docs.google.com/spreadsheets/d/СКОПИРУЙТЕ_ЭТУ_ЧАСТЬ/edit
                                       ^^^^^^^^^^^^^^^^^^^^
```

#### 3.6 Предоставление доступа ⚠️ Важно!

1. Нажмите кнопку **"Поделиться"**
2. Вставьте `client_email` из credentials.json
3. Дайте права **"Редактор"**
4. Снимите галочку "Уведомить"
5. Нажмите **Поделиться**

---

### Шаг 4: Установка Claude Code CLI 🧠

```bash
# Глобальная установка
npm install -g @anthropic-ai/claude-code

# Авторизация (откроет браузер)
claude login
```

<details>
<summary>❓ Нет Node.js?</summary>

Скачайте с [nodejs.org](https://nodejs.org/) (LTS версию)

</details>

---

### Шаг 5: Настройка переменных

Создайте файл `.env` в папке бота:

```env
# Платформа: telegram, whatsapp или both
BOT_PLATFORM=telegram

# Telegram
BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz

# Google Sheets
GOOGLE_SHEET_ID=id_вашей_таблицы
CREDENTIALS_PATH=credentials.json

# Ваш Telegram ID (узнать у @userinfobot)
ADMIN_USER_ID=123456789
```

---

### Шаг 6: Запуск! 🎉

```bash
python bot.py
```

Вы увидите:
```
============================================================
🔗 Smart Link Collector Bot v2.0
📱 Platform: telegram
============================================================
✅ [Sheets] Connected to Google Sheets
🚀 [Telegram] Starting bot...
```

**Теперь отправьте ссылку боту!**

---

## 💬 Настройка WhatsApp (Опционально)

Хотите WhatsApp вместо (или вместе с) Telegram?

### Шаг 1: Создание аккаунта Twilio

1. Перейдите на [twilio.com](https://www.twilio.com/try-twilio)
2. Зарегистрируйтесь бесплатно
3. Подтвердите номер телефона

### Шаг 2: Активация WhatsApp Sandbox

1. В консоли: **Messaging** → **Try it out** → **Send a WhatsApp message**
2. Следуйте инструкциям для подключения к sandbox
3. Запишите **Twilio WhatsApp номер**: `whatsapp:+14155238886`

### Шаг 3: Получение API ключей

1. **Console** → **Account** → **API keys & tokens**
2. Скопируйте:
   - **Account SID**: `ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`
   - **Auth Token**: `your_auth_token_here`

### Шаг 4: Настройка Webhook

1. **Messaging** → **Settings** → **WhatsApp sandbox settings**
2. Укажите URL: `https://ваш-сервер.com/webhook/whatsapp`

> 💡 Для локального тестирования: [ngrok](https://ngrok.com/) — `ngrok http 5000`

### Шаг 5: Обновите .env

```env
BOT_PLATFORM=whatsapp
# или BOT_PLATFORM=both для Telegram + WhatsApp

# WhatsApp / Twilio
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
WHATSAPP_WEBHOOK_PORT=5000
```

### Шаг 6: Установите Flask

```bash
pip install flask twilio
```

---

## 🐛 Решение проблем

| Проблема | Решение |
|----------|---------|
| `❌ [Sheets] Initialization failed` | Проверьте путь к credentials.json и доступ к таблице |
| `Claude not found` | Выполните `claude login` |
| Ошибки таймаута | Увеличьте `CLAUDE_TIMEOUT` |
| Бот не отвечает | Проверьте `BOT_TOKEN` |
| WhatsApp не получает | Проверьте webhook URL |

---

<div align="center">

**Сделано с ❤️ [CREATMAN](https://github.com/creatman)**

⭐ Поставьте звезду, если проект помог!

</div>
