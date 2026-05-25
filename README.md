# Smart Link Collector

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/CreatmanCEO/smart-link-collector?style=flat)](https://github.com/CreatmanCEO/smart-link-collector/stargazers)
[![Validate](https://github.com/CreatmanCEO/smart-link-collector/actions/workflows/validate.yml/badge.svg)](https://github.com/CreatmanCEO/smart-link-collector/actions/workflows/validate.yml)
![Status](https://img.shields.io/badge/status-stable-brightgreen)
![Platform](https://img.shields.io/badge/platform-Python%203.10%2B-3776ab?logo=python&logoColor=white)

Telegram and WhatsApp bot that takes a product URL, asks Claude to extract the spec, and appends a row to your Google Sheet — with category detection, dynamic columns, and duplicate checks. Built as a single Python script.

## Why this exists

Comparing products across 20 tabs is the worst part of any major purchase. Existing "save link" tools either store the URL only or dump unstructured page text. This bot reads the page, lets an LLM pull out the structured fields that actually matter for that category (car / phone / apartment / laptop / …), and writes them into a tidy spreadsheet you can sort and filter.

## How it works

1. You send a product link to the Telegram bot or WhatsApp number (Twilio).
2. The bot fetches the page (`httpx`) and hands the HTML/text to Claude.
3. Claude classifies the category and returns a JSON spec.
4. The bot maps the spec to columns in your Google Sheet (`gspread`), creating new columns on the fly when a category introduces a new field.
5. Duplicates (same URL, or same canonical product fingerprint) are skipped.
6. Batches and rate limits are handled so a flood of links doesn't trip Google or Twilio quotas.

## Tech stack

| Layer | Tool |
|---|---|
| Runtime | Python 3.10+ |
| Telegram | `aiogram` 3.x |
| WhatsApp | `twilio` + `flask` webhook |
| LLM | Anthropic Claude API |
| Storage | Google Sheets via `gspread` + `oauth2client` |
| HTTP | `httpx` |
| Config | `python-dotenv` |

## Quick start

```bash
git clone https://github.com/CreatmanCEO/smart-link-collector.git
cd smart-link-collector
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # fill TELEGRAM_BOT_TOKEN, ANTHROPIC_API_KEY, GOOGLE creds, etc.
python bot.py
```

WhatsApp is optional — set the Twilio variables in `.env` and run the Flask webhook on a publicly reachable host.

## Supported link formats

The bot handles product URLs from most major platforms. Categories are detected automatically by the LLM:

| Category | Example sources | Typical extracted fields |
|---|---|---|
| Cars | auto.ru, avito, drom | Make, model, year, mileage, engine, price |
| Phones / laptops | DNS, M.Video, citilink | Brand, model, RAM, storage, display, price |
| Apartments | Cian, Avito, Domclick | Rooms, area, floor, address, price |
| Appliances | any e-commerce | Brand, model, power, dimensions, price |
| Generic | any URL | Title, price, description |

New categories are added on the fly when the LLM encounters an unfamiliar product type.

## Example workflow

```
User  -->  sends avito.ru/cars/... link to Telegram bot
Bot   -->  fetches page HTML via httpx
Bot   -->  sends HTML to Claude: "extract car spec as JSON"
Claude -->  { "category": "car", "make": "Toyota", "model": "Camry", ... }
Bot   -->  finds or creates "car" columns in Google Sheet
Bot   -->  appends row, replies "Added: Toyota Camry 2023 — 2,800,000 RUB"
```

## Architecture

```
Telegram / WhatsApp
        |
    bot.py (aiogram / Flask-Twilio)
        |
   +---------+-----------+
   |         |           |
 httpx    Claude API   gspread
 (fetch)  (extract)    (write)
```

Single-process, single-file design. No database, no queue — Google Sheets is the persistence layer. Rate limiting is handled in-process with simple token-bucket logic.

## Limitations

- LLM extraction is only as good as the page. Heavily-JS sites that ship empty HTML (some marketplaces) can return thin specs.
- Categories are detected by the LLM; rare categories may collapse into a generic "other" schema until the prompt is tuned.
- One Google Sheet per deployment. Multi-user/multi-sheet routing is not built in.
- Twilio's WhatsApp sandbox has its own onboarding step; production WhatsApp requires an approved sender.
- No persistent DB — duplicate detection relies on the sheet itself.

EOF
