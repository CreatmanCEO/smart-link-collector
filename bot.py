#!/usr/bin/env python3
"""
🔗 Smart Link Collector Bot v2.0
Multi-platform bot (Telegram + WhatsApp) that automatically analyzes links
and adds products to Google Sheets using AI.

Features:
- 🤖 AI-powered link analysis using Claude
- 📱 Telegram & WhatsApp support
- 🏷️ Automatic category detection
- 📊 Dynamic column generation
- 📦 Batch processing with progress
- 🔄 Duplicate detection
- ⏱️ Rate limiting protection

Author: CREATMAN
License: MIT
"""

import os
import asyncio
import logging
import json
import re
import random
from datetime import datetime
from typing import Dict, List, Any, Optional
from collections import defaultdict
from abc import ABC, abstractmethod

# Environment
from dotenv import load_dotenv
load_dotenv()

# ==============================================================================
# CONFIGURATION
# ==============================================================================

# Bot Platform (telegram, whatsapp, or both)
BOT_PLATFORM = os.getenv("BOT_PLATFORM", "telegram").lower()

# Telegram settings
TELEGRAM_BOT_TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")

# WhatsApp / Twilio settings
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER")  # e.g., "whatsapp:+14155238886"
WHATSAPP_WEBHOOK_PORT = int(os.getenv("WHATSAPP_WEBHOOK_PORT", "5000"))

# Google Sheets
GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
CREDENTIALS_PATH = os.getenv("CREDENTIALS_PATH", "credentials.json")

# Admin
ADMIN_USER_ID = os.getenv("ADMIN_USER_ID", "")

# Claude CLI timeout (seconds)
CLAUDE_TIMEOUT = 120

# Rate limiting settings
RATE_LIMIT_MIN_DELAY = 5  # Minimum delay between requests (seconds)
RATE_LIMIT_MAX_DELAY = 10  # Maximum delay between requests (seconds)

# Message grouping timeout (seconds)
MESSAGE_GROUPING_TIMEOUT = 2.5

# ==============================================================================
# LOGGING
# ==============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# ==============================================================================
# GOOGLE SHEETS AGENT
# ==============================================================================

class SheetsAgent:
    """Agent for working with Google Sheets"""

    def __init__(self):
        self.client = None
        self.sheet = None
        self._init_client()

    def _init_client(self):
        """Initialize Google Sheets client"""
        try:
            import gspread
            from oauth2client.service_account import ServiceAccountCredentials

            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]
            creds = ServiceAccountCredentials.from_json_keyfile_name(
                CREDENTIALS_PATH, scope
            )
            self.client = gspread.authorize(creds)
            self.sheet = self.client.open_by_key(GOOGLE_SHEET_ID)
            logger.info("✅ [Sheets] Connected to Google Sheets")
        except Exception as e:
            logger.error(f"❌ [Sheets] Initialization failed: {e}")

    def get_categories(self) -> List[str]:
        """Get list of all categories (worksheets)"""
        try:
            exclude = ['Settings', 'Config', 'Template']
            categories = [ws.title for ws in self.sheet.worksheets() if ws.title not in exclude]
            return categories
        except Exception as e:
            logger.error(f"[Sheets] Get categories failed: {e}")
            return []

    def category_exists(self, category: str) -> bool:
        """Check if category exists"""
        try:
            self.sheet.worksheet(category)
            return True
        except:
            return False

    def create_category(self, category: str, columns: List[str]) -> bool:
        """Create new category with columns"""
        try:
            cols_count = max(len(columns), 30)
            worksheet = self.sheet.add_worksheet(title=category, rows=1000, cols=cols_count)
            worksheet.append_row(columns)
            worksheet.format('1:1', {
                'textFormat': {'bold': True},
                'backgroundColor': {'red': 0.9, 'green': 0.9, 'blue': 0.9}
            })
            logger.info(f"✅ [Sheets] Created category '{category}'")
            return True
        except Exception as e:
            logger.error(f"[Sheets] Create category failed: {e}")
            return False

    def get_columns(self, category: str) -> List[str]:
        """Get columns of category"""
        try:
            worksheet = self.sheet.worksheet(category)
            return worksheet.row_values(1)
        except:
            return []

    def add_columns(self, category: str, new_columns: List[str]) -> bool:
        """Add new columns to category"""
        try:
            worksheet = self.sheet.worksheet(category)
            existing = worksheet.row_values(1)
            to_add = [col for col in new_columns if col not in existing]
            if not to_add:
                return True
            start_col = len(existing) + 1
            for i, col in enumerate(to_add):
                worksheet.update_cell(1, start_col + i, col)
            return True
        except Exception as e:
            logger.error(f"[Sheets] Add columns failed: {e}")
            return False

    def add_product(self, category: str, product_data: Dict[str, str]) -> bool:
        """Add product to category"""
        try:
            worksheet = self.sheet.worksheet(category)
            headers = worksheet.row_values(1)
            row = [product_data.get(header, "") for header in headers]
            worksheet.append_row(row)
            logger.info(f"✅ [Sheets] Added product to '{category}'")
            return True
        except Exception as e:
            logger.error(f"[Sheets] Add product failed: {e}")
            return False

    def get_products(self, category: str) -> List[Dict]:
        """Get all products from category"""
        try:
            worksheet = self.sheet.worksheet(category)
            return worksheet.get_all_records()
        except:
            return []

    def check_duplicate(self, category: str, link: str) -> bool:
        """Check if product with this link already exists"""
        try:
            if not self.category_exists(category):
                return False
            products = self.get_products(category)
            for product in products:
                product_link = product.get('Link', product.get('Ссылка', ''))
                if product_link and product_link.strip() == link.strip():
                    return True
            return False
        except:
            return False

# ==============================================================================
# PRODUCT ANALYZER AGENT
# ==============================================================================

class ProductAnalyzerAgent:
    """Agent for analyzing links using Claude CLI"""

    async def fetch_page_content(self, url: str) -> str:
        """Fetch page content for analysis"""
        try:
            import httpx
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
            }
            async with httpx.AsyncClient(follow_redirects=True, timeout=15.0) as client:
                response = await client.get(url, headers=headers)
                if response.status_code == 200:
                    html = response.text

                    # Extract metadata
                    title = ""
                    title_match = re.search(r'<title[^>]*>([^<]+)</title>', html, re.IGNORECASE)
                    if title_match:
                        title = title_match.group(1).strip()

                    description = ""
                    desc_match = re.search(r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)["\']', html, re.IGNORECASE)
                    if desc_match:
                        description = desc_match.group(1).strip()

                    og_title = re.search(r'<meta[^>]*property=["\']og:title["\'][^>]*content=["\']([^"\']+)["\']', html, re.IGNORECASE)
                    if og_title:
                        title = og_title.group(1).strip() or title

                    og_desc = re.search(r'<meta[^>]*property=["\']og:description["\'][^>]*content=["\']([^"\']+)["\']', html, re.IGNORECASE)
                    if og_desc:
                        description = og_desc.group(1).strip() or description

                    return f"Title: {title}\nDescription: {description}"
                return ""
        except Exception as e:
            logger.error(f"[Analyzer] Failed to fetch: {e}")
            return ""

    async def analyze_link(self, link: str) -> Dict[str, Any]:
        """Analyze link and extract product information"""
        logger.info(f"🔍 [Analyzer] Analyzing: {link[:60]}")
        try:
            page_content = await self.fetch_page_content(link)

            prompt = f"""Analyze this product link and extract information:

Link: {link}

Page data:
{page_content if page_content else "(could not load page)"}

Determine:
1. Product category (single word: Cars, Furniture, Electronics, RealEstate, Clothing, etc.)
2. Product name
3. All parameters that can be extracted

Return ONLY JSON:
{{
    "category": "category name",
    "name": "product name",
    "parameters": {{
        "Brand": "value",
        "Model": "value",
        "Price": "value",
        "Link": "{link}"
    }},
    "columns": ["Brand", "Model", "Year", "Price", "Description", "Seller", "Location", "Link"]
}}

IMPORTANT:
- columns = ALL useful columns for this product type
- Always include "Link" column
- Extract maximum information from page data
"""

            result = await asyncio.create_subprocess_exec(
                "claude",
                "--print",
                "--dangerously-skip-permissions",
                "--model", "claude-sonnet-4-5-20250929",
                "-p", prompt,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            try:
                stdout, stderr = await asyncio.wait_for(
                    result.communicate(),
                    timeout=CLAUDE_TIMEOUT
                )
            except asyncio.TimeoutError:
                result.kill()
                await result.wait()
                return {"error": "Timeout"}

            if result.returncode != 0:
                return {"error": stderr.decode()}

            output = stdout.decode().strip()

            try:
                data = json.loads(output)
                logger.info(f"✅ [Analyzer] Category: {data.get('category')}")
                return data
            except:
                json_match = re.search(r'\{.*\}', output, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
                return {"error": "Failed to parse response"}

        except Exception as e:
            logger.error(f"[Analyzer] Analysis failed: {e}")
            return {"error": str(e)}

# ==============================================================================
# CHAT AGENT
# ==============================================================================

class ChatAgent:
    """Agent for natural conversation"""

    async def respond(self, user_message: str) -> str:
        """Generate response to user message"""
        try:
            prompt = f"""You are a helpful assistant in a bot that helps manage product links.
The user sent: {user_message}

Respond helpfully and concisely.
If asking about how the bot works, explain:
- Send any product link to analyze and add to Google Sheets
- Send multiple links for batch processing
- Data is automatically categorized

Keep response under 500 characters."""

            result = await asyncio.create_subprocess_exec(
                "claude",
                "--print",
                "--dangerously-skip-permissions",
                "--model", "claude-haiku-4-5-20251001",
                "-p", prompt,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            try:
                stdout, stderr = await asyncio.wait_for(
                    result.communicate(),
                    timeout=30
                )
            except asyncio.TimeoutError:
                result.kill()
                return "Sorry, request timed out."

            if result.returncode != 0:
                return "Sorry, I couldn't process your message."

            return stdout.decode().strip()[:1000]

        except Exception as e:
            logger.error(f"[Chat] Error: {e}")
            return "Sorry, something went wrong."

# ==============================================================================
# BATCH PROCESSOR
# ==============================================================================

async def process_links_batch(
    links: List[str],
    sheets_agent: SheetsAgent,
    product_analyzer: ProductAnalyzerAgent,
    progress_callback=None
) -> Dict[str, Any]:
    """Process list of links with progress updates"""
    total = len(links)
    results = {
        'success': [],
        'duplicates': [],
        'errors': [],
        'categories': defaultdict(int)
    }

    for idx, link in enumerate(links, 1):
        try:
            logger.info(f"📦 [Batch] {idx}/{total}: {link[:50]}")

            analysis = await product_analyzer.analyze_link(link)

            if "error" in analysis:
                results['errors'].append({'link': link[:50], 'error': analysis['error'][:100]})
            else:
                category = analysis.get('category', 'Products')
                name = analysis.get('name', 'Unknown')
                parameters = analysis.get('parameters', {})
                columns = analysis.get('columns', list(parameters.keys()))

                if sheets_agent.check_duplicate(category, link):
                    results['duplicates'].append({'category': category, 'name': name})
                else:
                    if not sheets_agent.category_exists(category):
                        sheets_agent.create_category(category, columns)
                    else:
                        existing_columns = sheets_agent.get_columns(category)
                        new_columns = [col for col in columns if col not in existing_columns]
                        if new_columns:
                            sheets_agent.add_columns(category, new_columns)

                    if sheets_agent.add_product(category, parameters):
                        results['success'].append({'category': category, 'name': name})
                        results['categories'][category] += 1

            # Progress callback
            if progress_callback and (idx % 2 == 0 or idx == total):
                await progress_callback(idx, total, results)

            # Rate limiting
            if idx < total:
                delay = random.uniform(RATE_LIMIT_MIN_DELAY, RATE_LIMIT_MAX_DELAY)
                await asyncio.sleep(delay)

        except Exception as e:
            logger.error(f"[Batch] Error: {e}")
            results['errors'].append({'link': link[:50], 'error': str(e)[:100]})

    return results

# ==============================================================================
# MESSENGER CONNECTORS (Abstract Base)
# ==============================================================================

class MessengerConnector(ABC):
    """Base class for messenger connectors"""

    def __init__(self, sheets_agent: SheetsAgent, product_analyzer: ProductAnalyzerAgent, chat_agent: ChatAgent):
        self.sheets = sheets_agent
        self.analyzer = product_analyzer
        self.chat = chat_agent
        self.pending_messages = {}  # {user_id: {'links': [], 'task': Task}}
        self.pending_links = {}     # {user_id: link or {'links': [], 'is_batch': True}}

    @abstractmethod
    async def send_message(self, user_id: str, text: str, buttons=None):
        """Send message to user"""
        pass

    @abstractmethod
    async def edit_message(self, user_id: str, message_id: str, text: str, buttons=None):
        """Edit existing message"""
        pass

    @abstractmethod
    async def start(self):
        """Start the connector"""
        pass

    async def process_grouped_messages(self, user_id: str):
        """Process grouped messages after timeout"""
        await asyncio.sleep(MESSAGE_GROUPING_TIMEOUT)

        if user_id not in self.pending_messages:
            return

        data = self.pending_messages.pop(user_id)
        links = data['links']

        if not links:
            return

        if len(links) == 1:
            self.pending_links[user_id] = links[0]
            await self.send_message(
                user_id,
                "🔗 Link detected!\n\nAdd this product to the sheet?",
                buttons=[("➕ Add Product", "confirm_single"), ("❌ Cancel", "cancel")]
            )
        else:
            self.pending_links[user_id] = {'links': links, 'is_batch': True}
            await self.send_message(
                user_id,
                f"🔗 Found {len(links)} links\n\n"
                f"Process all automatically?\n"
                f"• AI-powered analysis\n"
                f"• Auto category detection\n"
                f"• Duplicate checking",
                buttons=[("➕ Process All", "confirm_batch"), ("❌ Cancel", "cancel")]
            )

    async def handle_message(self, user_id: str, text: str):
        """Handle incoming message"""
        url_pattern = r'https?://[^\s]+'
        links = re.findall(url_pattern, text)

        if links:
            if user_id in self.pending_messages:
                self.pending_messages[user_id]['task'].cancel()
                self.pending_messages[user_id]['links'].extend(links)
            else:
                self.pending_messages[user_id] = {'links': links, 'task': None}

            task = asyncio.create_task(self.process_grouped_messages(user_id))
            self.pending_messages[user_id]['task'] = task
        else:
            # Regular message - use chat agent
            response = await self.chat.respond(text)
            await self.send_message(user_id, response)

    async def handle_callback(self, user_id: str, callback_data: str, message_id: str = None):
        """Handle button callback"""

        if callback_data == "confirm_single":
            link = self.pending_links.get(user_id)
            if not link or isinstance(link, dict):
                await self.send_message(user_id, "❌ Link not found")
                return

            self.pending_links.pop(user_id, None)
            await self.send_message(user_id, f"🔍 Analyzing link...")

            analysis = await self.analyzer.analyze_link(link)

            if "error" in analysis:
                await self.send_message(user_id, f"❌ Error: {analysis['error']}")
                return

            category = analysis.get("category", "Products")
            name = analysis.get("name", "Unknown")
            parameters = analysis.get("parameters", {})
            columns = analysis.get("columns", list(parameters.keys()))

            if self.sheets.check_duplicate(category, link):
                await self.send_message(user_id, f"🔄 Duplicate!\n\n{name} already exists in {category}")
                return

            if not self.sheets.category_exists(category):
                self.sheets.create_category(category, columns)
            else:
                existing = self.sheets.get_columns(category)
                new_cols = [c for c in columns if c not in existing]
                if new_cols:
                    self.sheets.add_columns(category, new_cols)

            if self.sheets.add_product(category, parameters):
                await self.send_message(
                    user_id,
                    f"✅ Product added!\n\n"
                    f"📁 Category: {category}\n"
                    f"📦 Name: {name}\n"
                    f"📊 Fields: {len(parameters)}"
                )
            else:
                await self.send_message(user_id, "❌ Error adding product")

        elif callback_data == "confirm_batch":
            data = self.pending_links.get(user_id, {})
            links = data.get('links', [])

            if not links:
                await self.send_message(user_id, "❌ Links not found")
                return

            self.pending_links.pop(user_id, None)
            status_msg = await self.send_message(user_id, f"🚀 Starting processing of {len(links)} links...")

            async def progress_callback(idx, total, results):
                text = (
                    f"📥 Batch Processing\n\n"
                    f"Progress: {idx}/{total}\n"
                    f"✅ Success: {len(results['success'])}\n"
                    f"🔄 Duplicates: {len(results['duplicates'])}\n"
                    f"❌ Errors: {len(results['errors'])}"
                )
                try:
                    await self.send_message(user_id, text)
                except:
                    pass

            results = await process_links_batch(
                links, self.sheets, self.analyzer, progress_callback
            )

            # Final report
            report = f"📊 Batch Report\n\nTotal: {len(links)}\n\n"
            if results['success']:
                report += f"✅ Added: {len(results['success'])}\n"
            if results['duplicates']:
                report += f"🔄 Duplicates: {len(results['duplicates'])}\n"
            if results['errors']:
                report += f"❌ Errors: {len(results['errors'])}\n"

            await self.send_message(user_id, report)

        elif callback_data == "cancel":
            self.pending_links.pop(user_id, None)
            await self.send_message(user_id, "❌ Cancelled")

# ==============================================================================
# TELEGRAM CONNECTOR
# ==============================================================================

class TelegramConnector(MessengerConnector):
    """Telegram bot connector using aiogram"""

    def __init__(self, sheets_agent, product_analyzer, chat_agent):
        super().__init__(sheets_agent, product_analyzer, chat_agent)

        from aiogram import Bot, Dispatcher, F
        from aiogram.filters import Command
        from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
        from aiogram.fsm.storage.memory import MemoryStorage

        self.bot = Bot(token=TELEGRAM_BOT_TOKEN)
        self.dp = Dispatcher(storage=MemoryStorage())
        self._setup_handlers()

    def _get_keyboard(self, buttons: List[tuple]) -> 'InlineKeyboardMarkup':
        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        keyboard = []
        for text, callback in buttons:
            keyboard.append([InlineKeyboardButton(text=text, callback_data=callback)])
        return InlineKeyboardMarkup(inline_keyboard=keyboard)

    def _get_main_keyboard(self) -> 'InlineKeyboardMarkup':
        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        return InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="➕ Add Product", callback_data="add_product"),
                InlineKeyboardButton(text="📂 Categories", callback_data="categories")
            ],
            [
                InlineKeyboardButton(text="📊 Stats", callback_data="stats"),
                InlineKeyboardButton(text="❓ Help", callback_data="help")
            ],
            [
                InlineKeyboardButton(text="📋 Open Sheet", url=f"https://docs.google.com/spreadsheets/d/{GOOGLE_SHEET_ID}")
            ]
        ])

    async def send_message(self, user_id: str, text: str, buttons=None):
        keyboard = self._get_keyboard(buttons) if buttons else self._get_main_keyboard()
        return await self.bot.send_message(int(user_id), text, reply_markup=keyboard, parse_mode="HTML")

    async def edit_message(self, user_id: str, message_id: str, text: str, buttons=None):
        keyboard = self._get_keyboard(buttons) if buttons else self._get_main_keyboard()
        await self.bot.edit_message_text(text, int(user_id), int(message_id), reply_markup=keyboard, parse_mode="HTML")

    def _setup_handlers(self):
        from aiogram import F
        from aiogram.filters import Command
        from aiogram.types import Message, CallbackQuery

        @self.dp.message(Command("start"))
        async def cmd_start(message: Message):
            await message.answer(
                "🔗 <b>Smart Link Collector</b>\n\n"
                "AI-powered bot for collecting and organizing product links.\n\n"
                "<b>How to use:</b>\n"
                "• Send any product link to analyze\n"
                "• Send multiple links for batch processing\n"
                "• Data is automatically added to Google Sheets\n\n"
                "Select an action:",
                reply_markup=self._get_main_keyboard(),
                parse_mode="HTML"
            )

        @self.dp.message(Command("help"))
        async def cmd_help(message: Message):
            await message.answer(
                "❓ <b>Help</b>\n\n"
                "<b>Adding products:</b>\n"
                "• Send a product link (any e-commerce site)\n"
                "• Bot analyzes and extracts info using AI\n"
                "• Data is added to Google Sheets\n\n"
                "<b>Batch processing:</b>\n"
                "• Send multiple links at once\n"
                "• Forward multiple messages\n"
                "• Bot groups and processes them\n\n"
                "<b>Features:</b>\n"
                "• Auto category detection\n"
                "• Dynamic column creation\n"
                "• Duplicate detection",
                reply_markup=self._get_main_keyboard(),
                parse_mode="HTML"
            )

        @self.dp.callback_query(F.data == "add_product")
        async def callback_add(callback: CallbackQuery):
            await callback.message.edit_text(
                "➕ <b>Add Product</b>\n\n"
                "Send a product link, and I will:\n"
                "• Detect the category\n"
                "• Extract all parameters\n"
                "• Add to Google Sheets\n\n"
                "Send the link:",
                parse_mode="HTML"
            )
            await callback.answer()

        @self.dp.callback_query(F.data == "categories")
        async def callback_categories(callback: CallbackQuery):
            categories = self.sheets.get_categories()
            if categories:
                text = f"📂 <b>Categories ({len(categories)})</b>\n\n"
                for cat in categories[:15]:
                    count = len(self.sheets.get_products(cat))
                    text += f"• {cat}: {count} items\n"
            else:
                text = "📂 No categories yet.\nSend a link to create one!"
            await callback.message.edit_text(text, reply_markup=self._get_main_keyboard(), parse_mode="HTML")
            await callback.answer()

        @self.dp.callback_query(F.data == "stats")
        async def callback_stats(callback: CallbackQuery):
            categories = self.sheets.get_categories()
            total = 0
            text = "📊 <b>Statistics</b>\n\n"
            for cat in categories[:10]:
                count = len(self.sheets.get_products(cat))
                total += count
                text += f"• {cat}: {count}\n"
            text += f"\n<b>Total:</b> {total} products"
            await callback.message.edit_text(text, reply_markup=self._get_main_keyboard(), parse_mode="HTML")
            await callback.answer()

        @self.dp.callback_query(F.data == "help")
        async def callback_help(callback: CallbackQuery):
            await callback.message.edit_text(
                "❓ <b>Help</b>\n\n"
                "Send any product link to analyze.\n"
                "Send multiple links for batch processing.",
                reply_markup=self._get_main_keyboard(),
                parse_mode="HTML"
            )
            await callback.answer()

        @self.dp.callback_query(F.data == "confirm_single")
        async def callback_confirm_single(callback: CallbackQuery):
            await self.handle_callback(str(callback.from_user.id), "confirm_single", str(callback.message.message_id))
            await callback.answer()

        @self.dp.callback_query(F.data == "confirm_batch")
        async def callback_confirm_batch(callback: CallbackQuery):
            await self.handle_callback(str(callback.from_user.id), "confirm_batch", str(callback.message.message_id))
            await callback.answer()

        @self.dp.callback_query(F.data == "cancel")
        async def callback_cancel(callback: CallbackQuery):
            await self.handle_callback(str(callback.from_user.id), "cancel")
            await callback.answer()

        @self.dp.message(F.text)
        async def handle_text(message: Message):
            await self.handle_message(str(message.from_user.id), message.text)

    async def start(self):
        from aiogram.types import BotCommand
        commands = [
            BotCommand(command="start", description="🏠 Main menu"),
            BotCommand(command="help", description="❓ Help"),
        ]
        await self.bot.set_my_commands(commands)
        logger.info("🚀 [Telegram] Starting bot...")
        await self.dp.start_polling(self.bot)

# ==============================================================================
# WHATSAPP CONNECTOR (Twilio)
# ==============================================================================

class WhatsAppConnector(MessengerConnector):
    """WhatsApp connector using Twilio"""

    def __init__(self, sheets_agent, product_analyzer, chat_agent):
        super().__init__(sheets_agent, product_analyzer, chat_agent)

        from twilio.rest import Client
        self.twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        self.whatsapp_number = TWILIO_WHATSAPP_NUMBER

    async def send_message(self, user_id: str, text: str, buttons=None):
        """Send WhatsApp message via Twilio"""
        try:
            # WhatsApp doesn't support inline buttons like Telegram
            # Add button options as text
            if buttons:
                text += "\n\n"
                for i, (label, _) in enumerate(buttons, 1):
                    text += f"{i}. {label}\n"
                text += "\nReply with number to select option."

            message = self.twilio_client.messages.create(
                body=text,
                from_=self.whatsapp_number,
                to=user_id
            )
            logger.info(f"📱 [WhatsApp] Sent message to {user_id}")
            return message.sid
        except Exception as e:
            logger.error(f"[WhatsApp] Send failed: {e}")
            return None

    async def edit_message(self, user_id: str, message_id: str, text: str, buttons=None):
        """WhatsApp doesn't support editing - send new message"""
        await self.send_message(user_id, text, buttons)

    async def handle_webhook(self, request_data: dict):
        """Handle incoming WhatsApp webhook"""
        try:
            from_number = request_data.get('From', '')
            body = request_data.get('Body', '').strip()

            if not from_number or not body:
                return

            user_id = from_number  # e.g., "whatsapp:+1234567890"

            # Check if it's a numeric reply (button selection)
            if body.isdigit():
                num = int(body)
                if user_id in self.pending_links:
                    if num == 1:
                        if isinstance(self.pending_links[user_id], dict):
                            await self.handle_callback(user_id, "confirm_batch")
                        else:
                            await self.handle_callback(user_id, "confirm_single")
                    elif num == 2:
                        await self.handle_callback(user_id, "cancel")
                return

            # Handle as regular message
            await self.handle_message(user_id, body)

        except Exception as e:
            logger.error(f"[WhatsApp] Webhook error: {e}")

    async def start(self):
        """Start Flask webhook server for WhatsApp"""
        from flask import Flask, request
        import threading

        app = Flask(__name__)

        @app.route('/webhook/whatsapp', methods=['POST'])
        def whatsapp_webhook():
            asyncio.run(self.handle_webhook(request.form.to_dict()))
            return 'OK', 200

        @app.route('/health', methods=['GET'])
        def health():
            return 'OK', 200

        def run_flask():
            app.run(host='0.0.0.0', port=WHATSAPP_WEBHOOK_PORT, debug=False)

        logger.info(f"🚀 [WhatsApp] Starting webhook server on port {WHATSAPP_WEBHOOK_PORT}...")
        thread = threading.Thread(target=run_flask, daemon=True)
        thread.start()

        # Keep running
        while True:
            await asyncio.sleep(3600)

# ==============================================================================
# MAIN
# ==============================================================================

async def main():
    logger.info("=" * 60)
    logger.info("🔗 Smart Link Collector Bot v2.0")
    logger.info(f"📱 Platform: {BOT_PLATFORM}")
    logger.info("=" * 60)

    # Initialize agents
    sheets_agent = SheetsAgent()
    product_analyzer = ProductAnalyzerAgent()
    chat_agent = ChatAgent()

    if BOT_PLATFORM == "telegram":
        connector = TelegramConnector(sheets_agent, product_analyzer, chat_agent)
        await connector.start()

    elif BOT_PLATFORM == "whatsapp":
        connector = WhatsAppConnector(sheets_agent, product_analyzer, chat_agent)
        await connector.start()

    elif BOT_PLATFORM == "both":
        # Run both connectors
        telegram = TelegramConnector(sheets_agent, product_analyzer, chat_agent)
        whatsapp = WhatsAppConnector(sheets_agent, product_analyzer, chat_agent)

        await asyncio.gather(
            telegram.start(),
            whatsapp.start()
        )

    else:
        logger.error(f"❌ Unknown platform: {BOT_PLATFORM}")
        logger.info("Supported: telegram, whatsapp, both")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("👋 Shutting down...")
    except Exception as e:
        logger.error(f"💥 Fatal error: {e}")
