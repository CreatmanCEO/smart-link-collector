# 🔗 Smart Link Collector Bot

**AI-powered Telegram bot that automatically analyzes product links and organizes them in Google Sheets.**

[English](#english) | [Русский](#russian)

---

<a name="english"></a>
## 🇬🇧 English

### Features

- **AI-Powered Analysis** - Uses Claude AI to analyze any product link and extract information
- **Auto Category Detection** - Automatically determines product category (Cars, Electronics, Furniture, etc.)
- **Dynamic Columns** - Creates appropriate columns based on product type
- **Batch Processing** - Send multiple links at once for bulk processing
- **Duplicate Detection** - Prevents adding the same product twice
- **Rate Limiting Protection** - Smart delays to avoid being blocked by websites
- **Real-time Progress** - Live updates during batch processing

### Prerequisites

- Python 3.10+
- [Claude Code CLI](https://github.com/anthropics/claude-code) installed and authenticated
- Telegram Bot Token
- Google Cloud Service Account with Sheets API access

### Installation

#### 1. Clone the repository

```bash
git clone https://github.com/yourusername/smart-link-collector.git
cd smart-link-collector
```

#### 2. Create virtual environment

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# or
.venv\Scripts\activate  # Windows
```

#### 3. Install dependencies

```bash
pip install -r requirements.txt
```

#### 4. Create Telegram Bot

1. Open Telegram and find [@BotFather](https://t.me/BotFather)
2. Send `/newbot` command
3. Follow instructions to create your bot
4. Copy the **Bot Token** (looks like `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

#### 5. Set up Google Sheets API

##### Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing)
3. Enable **Google Sheets API**:
   - Go to "APIs & Services" → "Library"
   - Search for "Google Sheets API"
   - Click "Enable"

##### Create Service Account

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "Service Account"
3. Fill in the details:
   - Service account name: `sheets-bot`
   - Click "Create and Continue"
   - Skip optional steps, click "Done"

##### Generate Credentials JSON

1. Click on the created service account
2. Go to "Keys" tab
3. Click "Add Key" → "Create new key"
4. Select **JSON** format
5. Download the file and rename it to `credentials.json`
6. Place it in the bot directory

##### Create Google Spreadsheet

1. Go to [Google Sheets](https://sheets.google.com/)
2. Create a new spreadsheet
3. Copy the **Spreadsheet ID** from the URL:
   ```
   https://docs.google.com/spreadsheets/d/SPREADSHEET_ID_HERE/edit
   ```
4. **Important:** Share the spreadsheet with the service account email:
   - Click "Share"
   - Add the service account email (found in `credentials.json` as `client_email`)
   - Give "Editor" access

#### 6. Install Claude Code CLI

```bash
npm install -g @anthropic-ai/claude-code
```

Then authenticate:

```bash
claude login
```

#### 7. Configure environment variables

Create `.env` file:

```env
BOT_TOKEN=your_telegram_bot_token
GOOGLE_SHEET_ID=your_spreadsheet_id
CREDENTIALS_PATH=credentials.json
ADMIN_USER_ID=your_telegram_user_id
```

To find your Telegram user ID, send a message to [@userinfobot](https://t.me/userinfobot)

#### 8. Run the bot

```bash
python bot.py
```

### Usage

1. **Single Link** - Send any product link to analyze and add
2. **Multiple Links** - Send several links (or forward multiple messages), bot will group and process them
3. **Commands**:
   - `/start` - Main menu
   - `/categories` - View categories
   - `/help` - Help

### Deployment (Linux Server)

#### Using systemd

Create service file `/etc/systemd/system/link-collector.service`:

```ini
[Unit]
Description=Smart Link Collector Bot
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/smart-link-collector
Environment="PATH=/path/to/smart-link-collector/.venv/bin"
ExecStart=/path/to/smart-link-collector/.venv/bin/python bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable link-collector
sudo systemctl start link-collector
```

### Configuration

Edit these constants in `bot.py`:

```python
CLAUDE_TIMEOUT = 120  # Claude CLI timeout (seconds)
RATE_LIMIT_MIN_DELAY = 5  # Min delay between requests
RATE_LIMIT_MAX_DELAY = 10  # Max delay between requests
MESSAGE_GROUPING_TIMEOUT = 2.5  # Time to wait for more messages
```

---

<a name="russian"></a>
## 🇷🇺 Русский

### Возможности

- **AI-анализ** - Использует Claude AI для анализа любых ссылок на товары
- **Автоопределение категорий** - Автоматически определяет тип товара (Автомобили, Электроника, Мебель и т.д.)
- **Динамические столбцы** - Создает подходящие столбцы для каждого типа товара
- **Пакетная обработка** - Отправляйте несколько ссылок сразу
- **Проверка дублей** - Не добавляет один и тот же товар дважды
- **Защита от блокировки** - Умные паузы между запросами
- **Прогресс в реальном времени** - Живые обновления при пакетной обработке

### Требования

- Python 3.10+
- [Claude Code CLI](https://github.com/anthropics/claude-code) установлен и авторизован
- Токен Telegram бота
- Service Account Google Cloud с доступом к Sheets API

### Установка

#### 1. Клонируйте репозиторий

```bash
git clone https://github.com/yourusername/smart-link-collector.git
cd smart-link-collector
```

#### 2. Создайте виртуальное окружение

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# или
.venv\Scripts\activate  # Windows
```

#### 3. Установите зависимости

```bash
pip install -r requirements.txt
```

#### 4. Создайте Telegram бота

1. Откройте Telegram и найдите [@BotFather](https://t.me/BotFather)
2. Отправьте команду `/newbot`
3. Следуйте инструкциям для создания бота
4. Скопируйте **Bot Token** (выглядит как `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

#### 5. Настройте Google Sheets API

##### Создание проекта Google Cloud

1. Перейдите в [Google Cloud Console](https://console.cloud.google.com/)
2. Создайте новый проект (или выберите существующий)
3. Включите **Google Sheets API**:
   - Перейдите в "APIs & Services" → "Library"
   - Найдите "Google Sheets API"
   - Нажмите "Enable"

##### Создание Service Account

1. Перейдите в "APIs & Services" → "Credentials"
2. Нажмите "Create Credentials" → "Service Account"
3. Заполните данные:
   - Service account name: `sheets-bot`
   - Нажмите "Create and Continue"
   - Пропустите необязательные шаги, нажмите "Done"

##### Получение credentials.json

1. Нажмите на созданный service account
2. Перейдите на вкладку "Keys"
3. Нажмите "Add Key" → "Create new key"
4. Выберите формат **JSON**
5. Скачайте файл и переименуйте в `credentials.json`
6. Поместите его в папку с ботом

##### Создание Google Таблицы

1. Перейдите в [Google Sheets](https://sheets.google.com/)
2. Создайте новую таблицу
3. Скопируйте **ID таблицы** из URL:
   ```
   https://docs.google.com/spreadsheets/d/ID_ТАБЛИЦЫ_ЗДЕСЬ/edit
   ```
4. **Важно:** Предоставьте доступ service account к таблице:
   - Нажмите "Поделиться"
   - Добавьте email service account (из `credentials.json`, поле `client_email`)
   - Дайте права "Редактор"

#### 6. Установите Claude Code CLI

```bash
npm install -g @anthropic-ai/claude-code
```

Затем авторизуйтесь:

```bash
claude login
```

#### 7. Настройте переменные окружения

Создайте файл `.env`:

```env
BOT_TOKEN=токен_вашего_бота
GOOGLE_SHEET_ID=id_вашей_таблицы
CREDENTIALS_PATH=credentials.json
ADMIN_USER_ID=ваш_telegram_id
```

Чтобы узнать свой Telegram ID, отправьте сообщение боту [@userinfobot](https://t.me/userinfobot)

#### 8. Запустите бота

```bash
python bot.py
```

### Использование

1. **Одна ссылка** - Отправьте ссылку на товар для анализа и добавления
2. **Несколько ссылок** - Отправьте несколько ссылок (или перешлите несколько сообщений), бот сгруппирует и обработает их
3. **Команды**:
   - `/start` - Главное меню
   - `/categories` - Просмотр категорий
   - `/help` - Справка

### Деплой на сервер (Linux)

#### Использование systemd

Создайте файл `/etc/systemd/system/link-collector.service`:

```ini
[Unit]
Description=Smart Link Collector Bot
After=network.target

[Service]
Type=simple
User=имя_пользователя
WorkingDirectory=/путь/к/smart-link-collector
Environment="PATH=/путь/к/smart-link-collector/.venv/bin"
ExecStart=/путь/к/smart-link-collector/.venv/bin/python bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Включите и запустите:

```bash
sudo systemctl enable link-collector
sudo systemctl start link-collector
```

### Настройка

Отредактируйте константы в `bot.py`:

```python
CLAUDE_TIMEOUT = 120  # Таймаут Claude CLI (секунды)
RATE_LIMIT_MIN_DELAY = 5  # Мин. пауза между запросами
RATE_LIMIT_MAX_DELAY = 10  # Макс. пауза между запросами
MESSAGE_GROUPING_TIMEOUT = 2.5  # Время ожидания новых сообщений
```

---

## License

MIT License - feel free to use, modify, and distribute.

## Author

Created with ❤️ by [CREATMAN](https://github.com/creatman)

## Contributing

Pull requests are welcome! For major changes, please open an issue first.
