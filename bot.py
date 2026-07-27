import telebot
import requests
import re
import json
import time
import io
from datetime import datetime
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = "8761211629:AAEkZCyBX4sinKkTOx5Wf5bGNVm0kxKjoFY"
ADMIN_ID = 7990697767
GROUP_LINK = "https://t.me/osinthere06"
DARK_SOULS_LINK = "https://t.me/+G6rmL1hYA-o2Mjk9"

bot = telebot.TeleBot(TOKEN)
API_URL = "https://exploitsindia.site/osint/api.php?key=anish-exploits&type=number&num="

BLOCKED_NUMBERS = ["8051854018", "9097976812", "7644803982", "9835683202", "9304391953"]

user_db = {}
user_cache = {}

# ========== DATABASE ==========
def get_user(user_id):
    return user_db.get(user_id)

def add_user(user_id, username):
    if user_id not in user_db:
        user_db[user_id] = {
            "username": username or "N/A",
            "access": True if user_id == ADMIN_ID else False,
            "joined_at": datetime.now().strftime("%d %b %Y, %H:%M:%S"),
            "total_commands": 0
        }
        return True
    return False

def update_user(user_id, **kwargs):
    if user_id in user_db:
        for key, value in kwargs.items():
            user_db[user_id][key] = value

def get_all_users():
    return user_db

def get_total_users():
    return len(user_db)

def get_users_with_access():
    return [uid for uid, data in user_db.items() if data.get("access")]

# ========== UTILITY ==========
def clean_number(raw):
    d = re.sub(r'\D', '', raw)
    if d.startswith('91') and len(d) == 12:
        d = d[2:]
    if len(d) > 10:
        d = d[-10:]
    return d if len(d) == 10 else None

def format_output(data, number, response_time, user_info):
    status = "✅ Success" if data.get('status') == 'success' and data.get('result') else "❌ Failed"
    results_count = len(data.get('result', [])) if data.get('result') else 0
    timestamp = datetime.utcnow().strftime("%d %b %Y, %H:%M:%S UTC")

    output = f"📱 PHONE SEARCH RESULTS\n\n"
    output += f"🔍 Search Details:\n"
    output += f"📱 Phone Number: {number}\n"
    output += f"✅ Status: {status}\n"
    output += f"📊 Results Found: {results_count}\n"
    output += f"⚡️ Response Time: {response_time:.2f}ms\n"
    output += f"📅 Timestamp: {timestamp}\n\n"

    output += f"👤 User Info:\n"
    output += f"👤 Requested by: @{user_info['username']}\n"
    output += f"🆔 User ID: {user_info['user_id']}\n\n"

    output += "───────────────────────────────────\n\n"
    output += "🔍 IПᄃΛЯПΛƬIӨП ӨSIПƬ\n\n"

    if data.get('status') == 'success' and data.get('result'):
        output += "🎉 SEARCH RESULTS FOUND!\n\n"
        for r in data['result']:
            output += f"📱 Number: {r.get('num', 'N/A')}\n"
            output += f"👤 Name: {r.get('name', 'N/A')}\n"
            output += f"👨‍👦 Father: {r.get('fname', 'N/A')}\n"
            output += f"🏠 Address: {r.get('address', 'N/A')}\n"
            output += f"📞 Alternate: {r.get('alt', 'N/A')}\n"
            output += f"📡 Circle: {r.get('circle', 'N/A')}\n"
            output += f"🪪 Aadhaar: {r.get('aadhar', 'N/A')}\n"
            output += "───────────────────────────────────\n"
    else:
        output += "❌ No results found for this number.\n"

    output += "\n───────────────────────────────────\n"
    output += "by @enigmatic_dude | Premium OSINT Tool"

    return output

def format_raw_output(data):
    raw = json.dumps(data, indent=2)
    return raw.replace("@Cyb3rS0ldier", "@enigmatic_dude")

def get_buttons(current_mode="designed"):
    keyboard = InlineKeyboardMarkup(row_width=2)
    toggle_label = "👁️ View Designed Output" if current_mode == "raw" else "👁️ View Raw Data"
    keyboard.add(
        InlineKeyboardButton(toggle_label, callback_data="toggle_output"),
        InlineKeyboardButton("Dark Souls 🌚 🥀", url=DARK_SOULS_LINK)
    )
    return keyboard

def get_group_join_buttons():
    keyboard = InlineKeyboardMarkup(row_width=1)
    keyboard.add(
        InlineKeyboardButton("🔗 Osint Group", url=GROUP_LINK),
        InlineKeyboardButton("Dark Souls 🌚 🥀", url=DARK_SOULS_LINK)
    )
    return keyboard

# ========== ADMIN PANEL ==========
def is_admin(user_id):
    return user_id == ADMIN_ID

def admin_menu_keyboard():
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("📊 Stats", callback_data="admin_stats"),
        InlineKeyboardButton("👥 Users List", callback_data="admin_users")
    )
    keyboard.add(
        InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast"),
        InlineKeyboardButton("⚙️ Access Control", callback_data="admin_access")
    )
    keyboard.add(
        InlineKeyboardButton("📤 Forward Message", callback_data="admin_forward")
    )
    return keyboard

# ========== COMMAND HANDLERS ==========

@bot.message_handler(commands=['start', 'help'])
def welcome(m):
    user_id = m.from_user.id
    username = m.from_user.username or "N/A"
    add_user(user_id, username)

    is_group = m.chat.type in ['group', 'supergroup']
    user = get_user(user_id)

    if is_group:
        bot.reply_to(m, "🔍 Use /num <number> in this group.\nExample: /num 9876543210")
    else:
        if user_id == ADMIN_ID:
            bot.reply_to(m, "🔍 Send /num <number>\nExample: /num 9876543210\n\n/admin - Admin panel")
        elif user and user.get("access"):
            bot.reply_to(m, "🔍 Send /num <number>\nExample: /num 9876543210")
        else:
            bot.reply_to(
                m,
                "❌ You are not authorized to use this bot in private chat.\n\n"
                "🔞 This is a restricted tool. Only approved members can access.\n"
                "💬 ask admin for access. @enigmatic_dude or\n\n"
                "👇 Join our group to get access:",
                reply_markup=get_group_join_buttons()
            )

@bot.message_handler(commands=['admin'])
def admin_panel(m):
    if not is_admin(m.from_user.id):
        bot.reply_to(m, "❌ You are not authorized to use admin panel.")
        return

    total = get_total_users()
    access = len(get_users_with_access())

    text = (
        f"🏛️ **ADMIN PANEL**\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 Total Users: {total}\n"
        f"✅ Users with Access: {access}\n"
        f"📅 Last Active: {datetime.now().strftime('%d %b %Y, %H:%M:%S')}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    )
    bot.reply_to(m, text, parse_mode="Markdown", reply_markup=admin_menu_keyboard())

@bot.message_handler(commands=['num'])
def num_cmd(m):
    user_id = m.from_user.id
    is_group = m.chat.type in ['group', 'supergroup']

    if user_id in user_db:
        user_db[user_id]['total_commands'] = user_db[user_id].get('total_commands', 0) + 1

    if not is_group:
        if user_id == ADMIN_ID:
            pass
        else:
            user = get_user(user_id)
            if not user or not user.get("access"):
                bot.reply_to(
                    m,
                    "❌ You are not authorized to use this bot.\n\n👇 Join our group to get access:",
                    reply_markup=get_group_join_buttons()
                )
                return

    parts = m.text.split()
    if len(parts) < 2:
        bot.reply_to(m, "Usage: /num 9876543210")
        return

    raw_number = parts[1]
    number = clean_number(raw_number)

    if not number:
        bot.reply_to(m, "❌ Invalid number. Enter 10 digits.")
        return

    if number in BLOCKED_NUMBERS:
        bot.reply_to(m, f"❌ Error: A request to the Telegram API was unsuccessful. Error code: 400. Description: Bad Request: can't parse entities: Can't find end of the entity starting at byte offset 1815")
        return

    start_time = time.time()

    try:
        resp = requests.get(API_URL + number, timeout=10)
        response_time = (time.time() - start_time) * 1000

        if resp.status_code != 200:
            bot.reply_to(m, f"❌ API error: {resp.status_code}")
            return

        data = resp.json()

        user_info = {
            'username': m.from_user.username or 'N/A',
            'user_id': m.from_user.id
        }

        designed_output = format_output(data, number, response_time, user_info)
        raw_output = format_raw_output(data)

        user_cache[user_id] = {
            "designed": designed_output,
            "raw": raw_output,
            "current": "designed"
        }

        # Send with parse_mode=None to avoid Markdown parsing errors
        msg = bot.reply_to(
            m,
            designed_output,
            parse_mode=None,
            reply_markup=get_buttons("designed")
        )
        user_cache[user_id]["msg_id"] = msg.message_id
        user_cache[user_id]["chat_id"] = msg.chat.id

    except Exception as e:
        bot.reply_to(m, f"❌ Error: {str(e)}")

# ========== CALLBACK HANDLER (FIXED RAW TOGGLE) ==========
@bot.callback_query_handler(func=lambda call: call.data == "toggle_output")
def toggle_output(call):
    user_id = call.from_user.id
    if user_id not in user_cache:
        bot.answer_callback_query(call.id, "Data expired. Send /num again.")
        return

    data = user_cache[user_id]
    current = data['current']

    if current == "designed":
        raw_text = data['raw']
        if len(raw_text) > 4000:
            # Send as file
            try:
                doc = io.BytesIO(raw_text.encode('utf-8'))
                bot.send_document(
                    call.message.chat.id,
                    document=doc,
                    caption="📄 Raw data is too long for a message, here's the full file.",
                    filename="raw_data.txt",
                    reply_to_message_id=call.message.message_id
                )
                bot.answer_callback_query(call.id, "Raw data sent as file!")
                return
            except Exception as e:
                bot.answer_callback_query(call.id, f"Error sending file: {str(e)}")
                return
        else:
            data['current'] = "raw"
            try:
                bot.edit_message_text(
                    raw_text,
                    chat_id=data['chat_id'],
                    message_id=data['msg_id'],
                    parse_mode=None,
                    reply_markup=get_buttons("raw")
                )
                bot.answer_callback_query(call.id)
            except Exception as e:
                bot.answer_callback_query(call.id, f"Error: {str(e)}")
    else:
        data['current'] = "designed"
        try:
            bot.edit_message_text(
                data['designed'],
                chat_id=data['chat_id'],
                message_id=data['msg_id'],
                parse_mode=None,
                reply_markup=get_buttons("designed")
            )
            bot.answer_callback_query(call.id)
        except Exception as e:
            bot.answer_callback_query(call.id, f"Error: {str(e)}")

# ========== ADMIN CALLBACKS ==========
@bot.callback_query_handler(func=lambda call: call.data.startswith("admin_"))
def admin_callbacks(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "Unauthorized.", show_alert=True)
        return

    data = call.data

    if data == "admin_stats":
        total = get_total_users()
        access = len(get_users_with_access())
        text = (
            f"📊 **STATISTICS**\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 Total Users: {total}\n"
            f"✅ Users with Access: {access}\n"
            f"📅 Today: {datetime.now().strftime('%d %b %Y')}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        )
        bot.edit_message_text(
            text,
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup().add(
                InlineKeyboardButton("🔙 Back", callback_data="admin_back")
            )
        )
        bot.answer_callback_query(call.id)

    elif data == "admin_users":
        users = get_all_users()
        if not users:
            text = "No users yet."
        else:
            text = "👥 **USER LIST**\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            for uid, info in list(users.items())[:50]:
                text += f"🆔 `{uid}` | @{info.get('username', 'N/A')} | {'✅' if info.get('access') else '❌'}\n"
            if len(users) > 50:
                text += f"\n... and {len(users) - 50} more users."
            text += f"\n\n📊 Total: {len(users)}"
        bot.edit_message_text(
            text,
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup().add(
                InlineKeyboardButton("🔙 Back", callback_data="admin_back")
            )
        )
        bot.answer_callback_query(call.id)

    elif data == "admin_broadcast":
        text = (
            "📢 **BROADCAST**\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "Send me a message (text, photo, video, document)\n"
            "and I'll broadcast it to all users.\n\n"
            "📌 Reply to this message with your broadcast content."
        )
        bot.edit_message_text(
            text,
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup().add(
                InlineKeyboardButton("🔙 Back", callback_data="admin_back")
            )
        )
        bot.register_next_step_handler(call.message, broadcast_handle)
        bot.answer_callback_query(call.id)

    elif data == "admin_access":
        text = (
            "⚙️ **ACCESS CONTROL**\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "Give or remove access to users.\n\n"
            "Commands:\n"
            "/give @username - Give access\n"
            "/remove @username - Remove access\n"
            "/list_access - List users with access\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        )
        bot.edit_message_text(
            text,
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup().add(
                InlineKeyboardButton("🔙 Back", callback_data="admin_back")
            )
        )
        bot.answer_callback_query(call.id)

    elif data == "admin_forward":
        text = (
            "📤 **FORWARD MESSAGE**\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "Forward any message to me and I'll send it to all users.\n\n"
            "Just forward a message (text, photo, video, etc.)"
        )
        bot.edit_message_text(
            text,
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup().add(
                InlineKeyboardButton("🔙 Back", callback_data="admin_back")
            )
        )
        bot.answer_callback_query(call.id)

    elif data == "admin_back":
        total = get_total_users()
        access = len(get_users_with_access())
        text = (
            f"🏛️ **ADMIN PANEL**\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 Total Users: {total}\n"
            f"✅ Users with Access: {access}\n"
            f"📅 Last Active: {datetime.now().strftime('%d %b %Y, %H:%M:%S')}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        )
        bot.edit_message_text(
            text,
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            parse_mode="Markdown",
            reply_markup=admin_menu_keyboard()
        )
        bot.answer_callback_query(call.id)

# ========== BROADCAST HANDLER ==========
def broadcast_handle(m):
    if not is_admin(m.from_user.id):
        return

    users = get_all_users()
    sent = 0
    failed = 0

    for uid in users:
        try:
            if m.text:
                bot.send_message(uid, f"📢 **BROADCAST**\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n{m.text}", parse_mode="Markdown")
            elif m.photo:
                bot.send_photo(uid, m.photo[-1].file_id, caption=f"📢 **BROADCAST**\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n{m.caption or ''}", parse_mode="Markdown")
            elif m.document:
                bot.send_document(uid, m.document.file_id, caption=f"📢 **BROADCAST**\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n{m.caption or ''}", parse_mode="Markdown")
            elif m.video:
                bot.send_video(uid, m.video.file_id, caption=f"📢 **BROADCAST**\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n{m.caption or ''}", parse_mode="Markdown")
            else:
                continue
            sent += 1
        except:
            failed += 1

    bot.send_message(ADMIN_ID, f"✅ Broadcast sent to {sent} users. ❌ Failed: {failed}")

# ========== ACCESS COMMANDS ==========
@bot.message_handler(commands=['give'])
def give_access(m):
    if not is_admin(m.from_user.id):
        return

    parts = m.text.split()
    if len(parts) < 2:
        bot.reply_to(m, "Usage: /give @username")
        return

    username = parts[1].replace('@', '')
    found = False

    for uid, info in user_db.items():
        if info.get('username', '').lower() == username.lower():
            update_user(uid, access=True)
            bot.reply_to(m, f"✅ Access granted to @{username}")
            found = True
            break

    if not found:
        bot.reply_to(m, f"❌ User @{username} not found. Make sure they have used the bot.")

@bot.message_handler(commands=['remove'])
def remove_access(m):
    if not is_admin(m.from_user.id):
        return

    parts = m.text.split()
    if len(parts) < 2:
        bot.reply_to(m, "Usage: /remove @username")
        return

    username = parts[1].replace('@', '')
    found = False

    for uid, info in user_db.items():
        if info.get('username', '').lower() == username.lower():
            update_user(uid, access=False)
            bot.reply_to(m, f"✅ Access removed from @{username}")
            found = True
            break

    if not found:
        bot.reply_to(m, f"❌ User @{username} not found.")

@bot.message_handler(commands=['list_access'])
def list_access(m):
    if not is_admin(m.from_user.id):
        return

    users = get_users_with_access()
    if not users:
        bot.reply_to(m, "No users have access.")
        return

    text = "✅ **USERS WITH ACCESS**\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    for uid in users[:50]:
        info = get_user(uid)
        text += f"🆔 `{uid}` | @{info.get('username', 'N/A')}\n"
    if len(users) > 50:
        text += f"\n... and {len(users) - 50} more."
    bot.reply_to(m, text, parse_mode="Markdown")

# ========== FORWARD ALL MESSAGES TO ADMIN ==========
@bot.message_handler(func=lambda m: True)
def forward_all_messages(m):
    user_id = m.from_user.id

    if is_admin(user_id):
        return
    if m.chat.type in ['group', 'supergroup']:
        return

    add_user(user_id, m.from_user.username or "N/A")

    try:
        text = f"📨 **FORWARDED MESSAGE**\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        text += f"👤 {m.from_user.first_name} (@{m.from_user.username or 'N/A'})\n"
        text += f"🆔 `{user_id}`\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

        if m.text:
            text += f"💬 {m.text}"
            bot.send_message(ADMIN_ID, text, parse_mode="Markdown")
        elif m.photo:
            bot.send_photo(ADMIN_ID, m.photo[-1].file_id, caption=text, parse_mode="Markdown")
        elif m.document:
            bot.send_document(ADMIN_ID, m.document.file_id, caption=text, parse_mode="Markdown")
        elif m.video:
            bot.send_video(ADMIN_ID, m.video.file_id, caption=text, parse_mode="Markdown")
        else:
            text += "📎 [Non-text message]"
            bot.send_message(ADMIN_ID, text, parse_mode="Markdown")
    except Exception as e:
        print(f"Forward error: {e}")

# ========== START ==========
print("✅ Bot is ready. Starting polling...")
bot.infinity_polling()