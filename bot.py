#!/usr/bin/env python3
"""
Smart Link Collector Bot v1.0
Telegram bot that automatically analyzes links and adds products to Google Sheets.

Features:
- AI-powered link analysis using Claude
- Automatic category detection and creation
- Dynamic column generation based on product type
- Batch processing with progress tracking
- Duplicate detection
- Rate limiting protection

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
from typing import Dict, List, Any
from collections import defaultdict

# Telegram
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# Google Sheets
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# Environment
from dotenv import load_dotenv

load_dotenv()

# ==============================================================================
# CONFIGURATION
# ==============================================================================

BOT_TOKEN = os.getenv("BOT_TOKEN")
GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
CREDENTIALS_PATH = os.getenv("CREDENTIALS_PATH", "credentials.json")
ADMIN_USER_ID = int(os.getenv("ADMIN_USER_ID", "0"))

# Claude CLI timeout (seconds)
CLAUDE_TIMEOUT = 120

# Rate limiting settings
RATE_LIMIT_MIN_DELAY = 5  # Minimum delay between requests (seconds)
RATE_LIMIT_MAX_DELAY = 10  # Maximum delay between requests (seconds)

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
# FSM STATES
# ==============================================================================

class ProductStates(StatesGroup):
    waiting_for_link = State()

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
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]
            creds = ServiceAccountCredentials.from_json_keyfile_name(
                CREDENTIALS_PATH, scope
            )
            self.client = gspread.authorize(creds)
            self.sheet = self.client.open_by_key(GOOGLE_SHEET_ID)
            logger.info("[Sheets Agent] Initialized successfully")
        except Exception as e:
            logger.error(f"[Sheets Agent] Initialization failed: {e}")

    def get_categories(self) -> List[str]:
        """Get list of all categories (worksheets)"""
        try:
            # Exclude service worksheets (customize as needed)
            exclude = ['Settings', 'Config', 'Template']
            categories = [ws.title for ws in self.sheet.worksheets() if ws.title not in exclude]
            logger.info(f"[Sheets Agent] Found {len(categories)} categories")
            return categories
        except Exception as e:
            logger.error(f"[Sheets Agent] Get categories failed: {e}")
            return []

    def category_exists(self, category: str) -> bool:
        """Check if category exists"""
        try:
            self.sheet.worksheet(category)
            return True
        except:
            return False

    def create_category(self, category: str, columns: List[str]) -> bool:
        """Create new category (worksheet) with specified columns"""
        try:
            cols_count = max(len(columns), 30)  # Minimum 30 columns for future fields
            worksheet = self.sheet.add_worksheet(title=category, rows=1000, cols=cols_count)
            worksheet.append_row(columns)
            worksheet.format('1:1', {
                'textFormat': {'bold': True},
                'backgroundColor': {'red': 0.9, 'green': 0.9, 'blue': 0.9}
            })
            logger.info(f"[Sheets Agent] Created category '{category}' with {len(columns)} columns")
            return True
        except Exception as e:
            logger.error(f"[Sheets Agent] Create category failed: {e}")
            return False

    def get_columns(self, category: str) -> List[str]:
        """Get columns of category"""
        try:
            worksheet = self.sheet.worksheet(category)
            headers = worksheet.row_values(1)
            return headers
        except Exception as e:
            logger.error(f"[Sheets Agent] Get columns failed: {e}")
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
            logger.info(f"[Sheets Agent] Added {len(to_add)} columns to '{category}'")
            return True
        except Exception as e:
            logger.error(f"[Sheets Agent] Add columns failed: {e}")
            return False

    def add_product(self, category: str, product_data: Dict[str, str]) -> bool:
        """Add product to category"""
        try:
            worksheet = self.sheet.worksheet(category)
            headers = worksheet.row_values(1)
            row = [product_data.get(header, "") for header in headers]
            worksheet.append_row(row)
            logger.info(f"[Sheets Agent] Added product to '{category}'")
            return True
        except Exception as e:
            logger.error(f"[Sheets Agent] Add product failed: {e}")
            return False

    def get_products(self, category: str) -> List[Dict]:
        """Get all products from category"""
        try:
            worksheet = self.sheet.worksheet(category)
            data = worksheet.get_all_records()
            logger.info(f"[Sheets Agent] Read {len(data)} products from '{category}'")
            return data
        except Exception as e:
            logger.error(f"[Sheets Agent] Get products failed: {e}")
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
        except Exception as e:
            logger.error(f"[Sheets Agent] Check duplicate failed: {e}")
            return False

# ==============================================================================
# PRODUCT ANALYZER AGENT
# ==============================================================================

class ProductAnalyzerAgent:
    """Agent for analyzing links and extracting product information using Claude CLI"""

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

                    # Extract title
                    title = ""
                    title_match = re.search(r'<title[^>]*>([^<]+)</title>', html, re.IGNORECASE)
                    if title_match:
                        title = title_match.group(1).strip()

                    # Extract meta description
                    description = ""
                    desc_match = re.search(r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)["\']', html, re.IGNORECASE)
                    if desc_match:
                        description = desc_match.group(1).strip()

                    # Extract og:title and og:description (often more detailed)
                    og_title = re.search(r'<meta[^>]*property=["\']og:title["\'][^>]*content=["\']([^"\']+)["\']', html, re.IGNORECASE)
                    if og_title:
                        title = og_title.group(1).strip() or title

                    og_desc = re.search(r'<meta[^>]*property=["\']og:description["\'][^>]*content=["\']([^"\']+)["\']', html, re.IGNORECASE)
                    if og_desc:
                        description = og_desc.group(1).strip() or description

                    result = f"Title: {title}\nDescription: {description}"
                    logger.info(f"[Product Analyzer] Fetched page: {title[:50]}")
                    return result
                else:
                    logger.warning(f"[Product Analyzer] HTTP {response.status_code} for {url}")
                    return ""
        except Exception as e:
            logger.error(f"[Product Analyzer] Failed to fetch page: {e}")
            return ""

    async def analyze_link(self, link: str) -> Dict[str, Any]:
        """Analyze link and extract product information"""
        logger.info(f"[Product Analyzer] Starting analysis of: {link[:50]}")
        try:
            # Fetch page content first
            page_content = await self.fetch_page_content(link)

            prompt = f"""Analyze this product link and extract information:

Link: {link}

Page data:
{page_content if page_content else "(could not load page)"}

Determine:
1. Product category (single word, e.g.: Cars, Furniture, Electronics, RealEstate, etc.)
2. Product name
3. All parameters that can be extracted

Return ONLY JSON in this format:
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
- columns is a list of ALL useful columns for this product type
- Always include "Link" column
- Extract as much information as possible from the page data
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

            # Try to parse JSON
            try:
                data = json.loads(output)
                logger.info(f"[Product Analyzer] Analyzed: {data.get('category')}")
                return data
            except:
                # If not JSON, try to extract JSON from text
                json_match = re.search(r'\{.*\}', output, re.DOTALL)
                if json_match:
                    data = json.loads(json_match.group())
                    return data
                return {"error": "Failed to parse response"}

        except Exception as e:
            logger.error(f"[Product Analyzer] Analysis failed: {e}")
            return {"error": str(e)}

# ==============================================================================
# CHAT AGENT
# ==============================================================================

class ChatAgent:
    """Agent for natural conversation"""

    async def respond(self, user_message: str) -> str:
        """Generate response to user message"""
        try:
            prompt = f"""You are a helpful assistant in a Telegram bot that helps manage product links.
The user sent: {user_message}

Respond helpfully and concisely. Use HTML formatting (allowed tags: <b>, <i>, <code>).
If they're asking about how the bot works, explain:
- Send any product link to analyze and add to Google Sheets
- Send multiple links at once for batch processing
- Use /start to see the main menu
- Use /categories to see existing categories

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
                await result.wait()
                return "Sorry, request timed out. Please try again."

            if result.returncode != 0:
                return "Sorry, I couldn't process your message."

            return stdout.decode().strip()[:1000]

        except Exception as e:
            logger.error(f"[Chat Agent] Error: {e}")
            return "Sorry, something went wrong."

# ==============================================================================
# UI HELPERS
# ==============================================================================

def get_main_keyboard() -> InlineKeyboardMarkup:
    """Main keyboard"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="➕ Add Product", callback_data="add_product"),
            InlineKeyboardButton(text="📂 Categories", callback_data="show_categories")
        ],
        [
            InlineKeyboardButton(text="📊 Stats", callback_data="stats"),
            InlineKeyboardButton(text="❓ Help", callback_data="help")
        ],
        [
            InlineKeyboardButton(text="📋 Open Sheet", url=f"https://docs.google.com/spreadsheets/d/{GOOGLE_SHEET_ID}")
        ]
    ])

def get_categories_keyboard(categories: List[str]) -> InlineKeyboardMarkup:
    """Categories keyboard"""
    buttons = []
    for cat in categories[:10]:  # Limit to 10 categories
        buttons.append([InlineKeyboardButton(text=f"📁 {cat}", callback_data=f"cat_{cat}")])
    buttons.append([InlineKeyboardButton(text="🔙 Back", callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_category_menu_keyboard(category: str) -> InlineKeyboardMarkup:
    """Category menu"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 Show Products", callback_data=f"show_products_{category}")],
        [InlineKeyboardButton(text="🔙 Back", callback_data="show_categories")]
    ])

# ==============================================================================
# BULK LINK PROCESSOR
# ==============================================================================

pending_messages = {}  # {user_id: {'links': [], 'task': Task, 'message': Message}}
pending_single_links = {}  # {user_id: link or {'links': [], 'is_batch': True}}
MESSAGE_GROUPING_TIMEOUT = 2.5  # seconds

async def process_grouped_messages(user_id: int):
    """Process grouped messages after timeout"""
    await asyncio.sleep(MESSAGE_GROUPING_TIMEOUT)

    if user_id not in pending_messages:
        return

    data = pending_messages.pop(user_id)
    links = data['links']
    message = data['message']

    if not links:
        return

    logger.info(f"[Grouping] Processing {len(links)} links for user {user_id}")

    if len(links) == 1:
        pending_single_links[user_id] = links[0]
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="➕ Add Product", callback_data="confirm_add_single")],
            [InlineKeyboardButton(text="❌ Cancel", callback_data="cancel_single")]
        ])
        await message.answer(
            "🔗 Link detected!\n\nAdd this product to the sheet?",
            reply_markup=keyboard
        )
    else:
        pending_single_links[user_id] = {'links': links, 'is_batch': True}
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="➕ Process All", callback_data="confirm_batch")],
            [InlineKeyboardButton(text="❌ Cancel", callback_data="cancel_batch")]
        ])
        await message.answer(
            f"🔗 <b>Found {len(links)} links</b>\n\n"
            f"Process all automatically?\n\n"
            f"• AI-powered analysis\n"
            f"• Auto category detection\n"
            f"• Duplicate checking\n"
            f"• Progress report",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

async def process_links_batch(links: List[str], status_msg: Message) -> Dict[str, Any]:
    """Process list of links with status updates"""
    total = len(links)
    results = {
        'success': [],
        'duplicates': [],
        'errors': [],
        'categories': defaultdict(int)
    }

    await status_msg.edit_text(
        f"📥 <b>Batch Processing</b>\n\n"
        f"Total links: {total}\n"
        f"Processed: 0/{total}\n"
        f"✅ Success: 0\n"
        f"🔄 Duplicates: 0\n"
        f"❌ Errors: 0",
        parse_mode="HTML"
    )

    for idx, link in enumerate(links, 1):
        try:
            logger.info(f"[Batch] Processing {idx}/{total}: {link[:50]}")

            analysis = await product_analyzer.analyze_link(link)

            if "error" in analysis:
                results['errors'].append({
                    'link': link[:50],
                    'error': analysis['error'][:100]
                })
            else:
                category = analysis.get('category', 'Products')
                name = analysis.get('name', 'Unknown')
                parameters = analysis.get('parameters', {})
                columns = analysis.get('columns', list(parameters.keys()))

                if sheets_agent.check_duplicate(category, link):
                    results['duplicates'].append({
                        'category': category,
                        'name': name
                    })
                    logger.info(f"[Batch] Duplicate: {name}")
                else:
                    if not sheets_agent.category_exists(category):
                        sheets_agent.create_category(category, columns)
                    else:
                        existing_columns = sheets_agent.get_columns(category)
                        new_columns = [col for col in columns if col not in existing_columns]
                        if new_columns:
                            sheets_agent.add_columns(category, new_columns)

                    if sheets_agent.add_product(category, parameters):
                        results['success'].append({
                            'category': category,
                            'name': name
                        })
                        results['categories'][category] += 1
                        logger.info(f"[Batch] Added: {name} to {category}")
                    else:
                        results['errors'].append({
                            'link': link[:50],
                            'error': 'Failed to add to sheet'
                        })

            # Update status every 2 links
            if idx % 2 == 0 or idx == total:
                status_text = (
                    f"📥 <b>Batch Processing</b>\n\n"
                    f"Total links: {total}\n"
                    f"Processed: {idx}/{total}\n"
                    f"✅ Success: {len(results['success'])}\n"
                    f"🔄 Duplicates: {len(results['duplicates'])}\n"
                    f"❌ Errors: {len(results['errors'])}"
                )
                try:
                    await status_msg.edit_text(status_text, parse_mode="HTML")
                except:
                    pass

                # Rate limiting with randomization
                delay = random.uniform(RATE_LIMIT_MIN_DELAY, RATE_LIMIT_MAX_DELAY)
                await asyncio.sleep(delay)

        except Exception as e:
            logger.error(f"[Batch] Error processing {link}: {e}")
            results['errors'].append({
                'link': link[:50],
                'error': str(e)[:100]
            })

    return results

# ==============================================================================
# BOT HANDLERS
# ==============================================================================

sheets_agent = SheetsAgent()
product_analyzer = ProductAnalyzerAgent()
chat_agent = ChatAgent()

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

async def setup_commands():
    from aiogram.types import BotCommand
    commands = [
        BotCommand(command="start", description="🏠 Main menu"),
        BotCommand(command="categories", description="📂 Show categories"),
        BotCommand(command="help", description="❓ Help"),
    ]
    await bot.set_my_commands(commands)
    logger.info("[Bot] Commands configured")

@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "🔗 <b>Smart Link Collector</b>\n\n"
        "AI-powered bot for collecting and organizing product links.\n\n"
        "<b>How to use:</b>\n"
        "• Send any product link to analyze\n"
        "• Send multiple links for batch processing\n"
        "• Data is automatically added to Google Sheets\n\n"
        "Select an action:",
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )

@dp.message(Command("categories"))
async def cmd_categories(message: Message):
    categories = sheets_agent.get_categories()
    if not categories:
        await message.answer("No categories yet. Send a product link to create one!")
    else:
        await message.answer(
            f"📂 <b>Categories ({len(categories)})</b>\n\nSelect a category:",
            reply_markup=get_categories_keyboard(categories),
            parse_mode="HTML"
        )

@dp.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "❓ <b>Help</b>\n\n"
        "<b>Adding products:</b>\n"
        "• Send a product link (any e-commerce site)\n"
        "• Bot analyzes and extracts product info\n"
        "• Data is added to Google Sheets automatically\n\n"
        "<b>Batch processing:</b>\n"
        "• Send multiple links at once\n"
        "• Forward multiple messages with links\n"
        "• Bot groups them and processes together\n\n"
        "<b>Features:</b>\n"
        "• Auto category detection\n"
        "• Dynamic column creation\n"
        "• Duplicate detection\n"
        "• Progress tracking",
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )

@dp.callback_query(F.data == "main_menu")
async def callback_main_menu(callback: CallbackQuery):
    await callback.message.edit_text(
        "🔗 <b>Smart Link Collector</b>\n\nSelect an action:",
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()

@dp.callback_query(F.data == "add_product")
async def callback_add_product(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "➕ <b>Add Product</b>\n\n"
        "Send a product link, and I will automatically:\n"
        "• Detect the category\n"
        "• Extract all parameters\n"
        "• Create necessary columns\n"
        "• Add to Google Sheets\n\n"
        "Send the link:",
        parse_mode="HTML"
    )
    await state.set_state(ProductStates.waiting_for_link)
    await callback.answer()

@dp.callback_query(F.data == "show_categories")
async def callback_show_categories(callback: CallbackQuery):
    categories = sheets_agent.get_categories()
    if not categories:
        await callback.message.edit_text(
            "📂 <b>Categories</b>\n\nNo categories yet.\n\nSend a product link to create one!",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Back", callback_data="main_menu")]
            ]),
            parse_mode="HTML"
        )
    else:
        await callback.message.edit_text(
            f"📂 <b>Categories ({len(categories)})</b>\n\nSelect a category:",
            reply_markup=get_categories_keyboard(categories),
            parse_mode="HTML"
        )
    await callback.answer()

@dp.callback_query(F.data.startswith("cat_"))
async def callback_category_menu(callback: CallbackQuery):
    category = callback.data[4:]
    products = sheets_agent.get_products(category)
    await callback.message.edit_text(
        f"📁 <b>{category}</b>\n\n"
        f"Products: {len(products)}\n\n"
        f"What to do?",
        reply_markup=get_category_menu_keyboard(category),
        parse_mode="HTML"
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("show_products_"))
async def callback_show_products(callback: CallbackQuery):
    category = callback.data[14:]
    products = sheets_agent.get_products(category)
    if not products:
        text = f"📁 <b>{category}</b>\n\nNo products yet."
    else:
        text = f"📁 <b>{category}</b> ({len(products)} products)\n\n"
        for i, product in enumerate(products[:5], 1):
            name = product.get('Name', product.get('name', product.get('Название', 'Unknown')))
            text += f"{i}. {name}\n"
        if len(products) > 5:
            text += f"\n... and {len(products) - 5} more"
    await callback.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Back", callback_data=f"cat_{category}")]
        ]),
        parse_mode="HTML"
    )
    await callback.answer()

@dp.callback_query(F.data == "stats")
async def callback_stats(callback: CallbackQuery):
    categories = sheets_agent.get_categories()
    total = 0
    stats_text = "📊 <b>Statistics</b>\n\n"
    for cat in categories[:10]:
        products = sheets_agent.get_products(cat)
        count = len(products)
        total += count
        stats_text += f"• {cat}: {count}\n"
    stats_text += f"\n<b>Total:</b> {total} products"
    await callback.message.edit_text(stats_text, reply_markup=get_main_keyboard(), parse_mode="HTML")
    await callback.answer()

@dp.callback_query(F.data == "help")
async def callback_help(callback: CallbackQuery):
    await callback.message.edit_text(
        "❓ <b>Help</b>\n\n"
        "Send any product link to analyze and add to Google Sheets.\n\n"
        "Send multiple links for batch processing.",
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()

@dp.callback_query(F.data == "confirm_add_single")
async def callback_confirm_add_single(callback: CallbackQuery):
    user_id = callback.from_user.id
    link = pending_single_links.get(user_id)

    if not link or isinstance(link, dict):
        await callback.message.edit_text("❌ Link not found.", reply_markup=get_main_keyboard())
        await callback.answer()
        return

    pending_single_links.pop(user_id, None)
    await callback.message.edit_text(f"🔍 Analyzing link...\n\n{link[:80]}")
    await callback.answer()

    logger.info(f"[Bot] Processing: {link[:80]}")

    analysis = await product_analyzer.analyze_link(link)

    if "error" in analysis:
        await callback.message.edit_text(
            "❌ Analysis error: " + analysis["error"],
            reply_markup=get_main_keyboard()
        )
        return

    category = analysis.get("category", "Products")
    name = analysis.get("name", "Unknown")
    parameters = analysis.get("parameters", {})
    columns = analysis.get("columns", list(parameters.keys()))

    if sheets_agent.check_duplicate(category, link):
        await callback.message.edit_text(
            f"🔄 <b>Duplicate found!</b>\n\n"
            f"<b>{name}</b> already exists in <b>{category}</b>",
            reply_markup=get_main_keyboard(),
            parse_mode="HTML"
        )
        return

    if not sheets_agent.category_exists(category):
        sheets_agent.create_category(category, columns)
    else:
        existing_columns = sheets_agent.get_columns(category)
        new_columns = [col for col in columns if col not in existing_columns]
        if new_columns:
            sheets_agent.add_columns(category, new_columns)

    success = sheets_agent.add_product(category, parameters)

    if success:
        await callback.message.edit_text(
            f"✅ <b>Product added!</b>\n\n"
            f"<b>Category:</b> {category}\n"
            f"<b>Name:</b> {name}\n"
            f"<b>Fields:</b> {len(parameters)}",
            reply_markup=get_main_keyboard(),
            parse_mode="HTML"
        )
    else:
        await callback.message.edit_text("❌ Error adding product", reply_markup=get_main_keyboard())

@dp.callback_query(F.data == "cancel_single")
async def callback_cancel_single(callback: CallbackQuery):
    user_id = callback.from_user.id
    pending_single_links.pop(user_id, None)
    await callback.message.edit_text("❌ Cancelled", reply_markup=get_main_keyboard())
    await callback.answer()

@dp.callback_query(F.data == "confirm_batch")
async def callback_confirm_batch(callback: CallbackQuery):
    user_id = callback.from_user.id
    data = pending_single_links.get(user_id, {})
    links = data.get('links', [])

    if not links:
        await callback.message.edit_text("❌ Links not found.", reply_markup=get_main_keyboard())
        await callback.answer()
        return

    pending_single_links.pop(user_id, None)
    await callback.message.edit_text(f"🚀 Starting processing of {len(links)} links...")
    await callback.answer()

    results = await process_links_batch(links, callback.message)

    # Final report
    report = "📊 <b>Batch Processing Report</b>\n\n"
    report += f"Total links: {len(links)}\n\n"

    if results['success']:
        report += f"✅ <b>Added: {len(results['success'])}</b>\n"
        if results['categories']:
            report += "By category:\n"
            for cat, count in results['categories'].items():
                report += f"  • {cat}: {count}\n"
        report += "\n"

    if results['duplicates']:
        report += f"🔄 <b>Duplicates: {len(results['duplicates'])}</b>\n"
        for dup in results['duplicates'][:3]:
            report += f"  • {dup['name'][:40]}\n"
        if len(results['duplicates']) > 3:
            report += f"  ... and {len(results['duplicates']) - 3} more\n"
        report += "\n"

    if results['errors']:
        report += f"❌ <b>Errors: {len(results['errors'])}</b>\n"
        for err in results['errors'][:3]:
            report += f"  • {err['error'][:50]}\n"

    await callback.message.edit_text(report, reply_markup=get_main_keyboard(), parse_mode="HTML")

@dp.callback_query(F.data == "cancel_batch")
async def callback_cancel_batch(callback: CallbackQuery):
    user_id = callback.from_user.id
    pending_single_links.pop(user_id, None)
    await callback.message.edit_text("❌ Cancelled", reply_markup=get_main_keyboard())
    await callback.answer()

@dp.message(ProductStates.waiting_for_link)
async def process_product_link(message: Message, state: FSMContext):
    link = message.text.strip()
    if not (link.startswith('http://') or link.startswith('https://')):
        await message.answer("❌ This doesn't look like a link. Try again:")
        return

    await message.answer("🔍 Analyzing link...")
    analysis = await product_analyzer.analyze_link(link)

    if "error" in analysis:
        await message.answer(f"❌ Analysis error: {analysis['error']}")
        await state.clear()
        return

    category = analysis.get('category', 'Products')
    name = analysis.get('name', 'Unknown')
    parameters = analysis.get('parameters', {})
    columns = analysis.get('columns', list(parameters.keys()))

    if not sheets_agent.category_exists(category):
        sheets_agent.create_category(category, columns)
    else:
        existing_columns = sheets_agent.get_columns(category)
        new_columns = [col for col in columns if col not in existing_columns]
        if new_columns:
            sheets_agent.add_columns(category, new_columns)

    success = sheets_agent.add_product(category, parameters)

    if success:
        await message.answer(
            f"✅ <b>Product added!</b>\n\n"
            f"<b>Category:</b> {category}\n"
            f"<b>Name:</b> {name}\n"
            f"<b>Fields:</b> {len(parameters)}",
            reply_markup=get_main_keyboard(),
            parse_mode="HTML"
        )
    else:
        await message.answer("❌ Error adding product")

    await state.clear()

@dp.message(F.text)
async def handle_text_message(message: Message, state: FSMContext):
    url_pattern = r'https?://[^\s]+'
    links = re.findall(url_pattern, message.text)

    if links:
        user_id = message.from_user.id

        if user_id in pending_messages:
            pending_messages[user_id]['task'].cancel()
            pending_messages[user_id]['links'].extend(links)
            logger.info(f"[Grouping] Added {len(links)} links, total: {len(pending_messages[user_id]['links'])}")
        else:
            pending_messages[user_id] = {
                'links': links,
                'message': message,
                'task': None
            }
            logger.info(f"[Grouping] Started buffer with {len(links)} links")

        task = asyncio.create_task(process_grouped_messages(user_id))
        pending_messages[user_id]['task'] = task
        pending_messages[user_id]['message'] = message
    else:
        response = await chat_agent.respond(message.text)
        await message.answer(response, parse_mode="HTML")

# ==============================================================================
# MAIN
# ==============================================================================

async def main():
    logger.info("=" * 60)
    logger.info("Smart Link Collector Bot - Starting")
    logger.info("=" * 60)

    logger.info("[Bot] Starting polling...")
    await setup_commands()
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("[Bot] Shutting down...")
    except Exception as e:
        logger.error(f"[Bot] Fatal error: {e}")
