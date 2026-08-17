from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
import json
import os

BOT_TOKEN = os.getenv"8511834672:AAFBmIx3r6iEE3n0s1eDQHEPrcwkwrTiUQ8"

ADMINS = [
    8689170506,
    8209962180,
]

USERS_FILE = "users.json"
BANNED_FILE = "banned.json"


def load_data(file_name):
    if not os.path.exists(file_name):
        return []

    with open(file_name, "r") as file:
        try:
            return json.load(file)
        except:
            return []


def save_data(file_name, data):
    with open(file_name, "w") as file:
        json.dump(data, file, indent=4)


users = load_data(USERS_FILE)
banned = load_data(BANNED_FILE)

reply_map = {}
ticket_number = 1000


# =========================
# START
# =========================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user

    if user.id in banned:
        await update.message.reply_text(
            "🚫 আপনি এই বট ব্যবহার করতে পারবেন না।"
        )
        return

    if user.id not in users:
        users.append(user.id)
        save_data(USERS_FILE, users)

    await update.message.reply_text(
        f"""👋 আসসালামু আলাইকুম {user.first_name}!

🌸 Welcome To Hasan Vai Bot

আপনার যেকোনো প্রশ্ন, সমস্যা, অভিযোগ বা পরামর্শ আমাদের পাঠাতে পারেন।

📩 শুধু আপনার মেসেজ লিখে Send করুন।

━━━━━━━━━━━━━━━━━━

📢 Official Channel
👉 @hasan_bot_store

👥 Official Group
👉 @buysell_adminhb

━━━━━━━━━━━━━━━━━━

🕒 আমাদের Admin যত দ্রুত সম্ভব আপনার মেসেজের উত্তর দেবেন।

❤️ Hasan Vai Bot ব্যবহার করার জন্য ধন্যবাদ।"""
    )


# =========================
# USER MESSAGE
# =========================
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    global ticket_number

    user = update.effective_user
    message = update.message

    if user.id in banned:
        return

    if user.id not in users:
        users.append(user.id)
        save_data(USERS_FILE, users)

    ticket_number += 1

    admin_text = f"""🔔 নতুন মেসেজ

🎫 Ticket: #{ticket_number}

👤 নাম: {user.first_name}
🆔 User ID: {user.id}
📛 Username: @{user.username if user.username else 'None'}

💬 Message:

{message.text}

━━━━━━━━━━━━━━

↩️ এই মেসেজে Reply দিলেই উত্তর User-এর কাছে চলে যাবে।"""

    for admin in ADMINS:

        try:

            sent = await context.bot.send_message(
                chat_id=admin,
                text=admin_text
            )

            reply_map[sent.message_id] = user.id

        except Exception:
            pass

    await message.reply_text(
        f"""✅ আপনার মেসেজ সফলভাবে গ্রহণ করা হয়েছে।

🎫 Ticket ID: #{ticket_number}

📨 আপনার মেসেজ Admin-এর কাছে পাঠানো হয়েছে।

🕒 অনুগ্রহ করে অপেক্ষা করুন।

📢 @hasan_bot_store
👥 @buysell_adminhb

❤️ Hasan Vai Bot"""
    )


# =========================
# ADMIN REPLY
# =========================
async def handle_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id not in ADMINS:
        return

    if not update.message.reply_to_message:
        return

    replied = update.message.reply_to_message.message_id

    if replied not in reply_map:
        return

    user_id = reply_map[replied]

    try:

        await context.bot.send_message(
            chat_id=user_id,
            text=f"""💬 Admin Reply

{update.message.text}

━━━━━━━━━━━━━━

❤️ Hasan Vai Bot"""
        )

        await update.message.reply_text(
            "✅ Reply সফলভাবে User-এর কাছে পাঠানো হয়েছে।"
        )

    except Exception as e:

        await update.message.reply_text(
            f"❌ Error:\n{e}"
        )


# =========================
# STATS
# =========================
async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id not in ADMINS:
        return

    total = len(users)
    banned_count = len(banned)

    await update.message.reply_text(
        f"""📊 BOT STATISTICS

👥 Total Users: {total}

🚫 Banned Users: {banned_count}

✅ Active Users: {total - banned_count}

👮 Total Admins: {len(ADMINS)}

━━━━━━━━━━━━━━

🤖 Hasan Vai Bot"""
    )


# =========================
# BAN
# =========================
async def ban_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id not in ADMINS:
        return

    if not context.args:

        await update.message.reply_text(
            "❌ User ID দিন।\n\n"
            "উদাহরণ:\n"
            "/ban 123456789"
        )

        return

    try:

        user_id = int(context.args[0])

    except ValueError:

        await update.message.reply_text(
            "❌ সঠিক User ID দিন।"
        )

        return

    if user_id in ADMINS:

        await update.message.reply_text(
            "❌ Admin-কে ban করা যাবে না।"
        )

        return

    if user_id in banned:

        await update.message.reply_text(
            "⚠️ এই User আগে থেকেই banned।"
        )

        return

    banned.append(user_id)

    save_data(BANNED_FILE, banned)

    await update.message.reply_text(
        f"""🚫 User Banned Successfully

🆔 User ID: {user_id}

এই User এখন থেকে Bot ব্যবহার করতে পারবে না।"""
    )


# =========================
# UNBAN
# =========================
async def unban_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id not in ADMINS:
        return

    if not context.args:

        await update.message.reply_text(
            "❌ User ID দিন।\n\n"
            "উদাহরণ:\n"
            "/unban 123456789"
        )

        return

    try:

        user_id = int(context.args[0])

    except ValueError:

        await update.message.reply_text(
            "❌ সঠিক User ID দিন।"
        )

        return

    if user_id not in banned:

        await update.message.reply_text(
            "⚠️ এই User banned নেই।"
        )

        return

    banned.remove(user_id)

    save_data(BANNED_FILE, banned)

    await update.message.reply_text(
        f"""✅ User Unbanned Successfully

🆔 User ID: {user_id}

এই User আবার Bot ব্যবহার করতে পারবে।"""
    )


# =========================
# BROADCAST
# =========================
async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id not in ADMINS:
        return

    if not context.args:

        await update.message.reply_text(
            "❌ Broadcast message দিন।\n\n"
            "উদাহরণ:\n"
            "/broadcast আজকের গুরুত্বপূর্ণ ঘোষণা!"
        )

        return

    text = " ".join(context.args)

    await update.message.reply_text(
        f"""📢 Broadcast শুরু হচ্ছে...

👥 মোট User: {len(users)}

⏳ অনুগ্রহ করে অপেক্ষা করুন..."""
    )

    success = 0
    failed = 0
    skipped = 0

    for user_id in users:

        if user_id in banned:

            skipped += 1
            continue

        try:

            await context.bot.send_message(
                chat_id=user_id,
                text=f"""📢 BROADCAST

{text}

━━━━━━━━━━━━━━

❤️ Hasan Vai Bot"""
            )

            success += 1

        except Exception:

            failed += 1

    await update.message.reply_text(
        f"""✅ Broadcast সম্পন্ন!

📨 সফল: {success}

❌ ব্যর্থ: {failed}

🚫 Banned বাদ: {skipped}"""
    )


# =========================
# HELP
# =========================
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        """🤖 Hasan Vai Bot

📩 আপনার সমস্যা বা প্রশ্ন লিখে পাঠান।

👨‍💻 Admin যত দ্রুত সম্ভব উত্তর দেবেন।

📢 Channel:
@hasan_bot_store

👥 Group:
@buysell_adminhb

❤️ ধন্যবাদ।"""
    )


# =========================
# MAIN
# =========================
def main():

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(
        CommandHandler("start", start)
    )

    app.add_handler(
        CommandHandler("help", help_command)
    )

    app.add_handler(
        CommandHandler("stats", stats_command)
    )

    app.add_handler(
        CommandHandler("ban", ban_command)
    )

    app.add_handler(
        CommandHandler("unban", unban_command)
    )

    app.add_handler(
        CommandHandler("broadcast", broadcast_command)
    )

    app.add_handler(
        MessageHandler(
            filters.REPLY & filters.TEXT,
            handle_reply
        )
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND & ~filters.REPLY,
            handle_message
        )
    )

    print("✅ Hasan Vai Bot Started Successfully...")

    app.run_polling()


if __name__ == "__main__":
    main()