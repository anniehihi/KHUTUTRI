import re
from telegram import Update
from telegram.ext import ContextTypes
from datetime import date

from db import cursor, db
from config import ADMIN_IDS

# 📌 Kiểm tra user đã setx chưa
def has_setx(user_id: int) -> bool:
    cursor.execute("SELECT x_username FROM user_profiles WHERE telegram_id=%s", (user_id,))
    row = cursor.fetchone()
    if row and row[0]:
        return True
    return False


# 📌 Lấy username X (nếu đã có)
def get_x_username(user_id: int) -> str | None:
    cursor.execute("SELECT x_username FROM user_profiles WHERE telegram_id=%s", (user_id,))
    row = cursor.fetchone()
    return row[0] if row and row[0] else None

# 📋 /checksetx
async def check_setx(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Người dùng tự kiểm tra xem đã setx chưa"""
    user_id = update.effective_user.id
    tg_user = update.effective_user.username or "Ẩn danh"

    cursor.execute("SELECT x_username FROM user_profiles WHERE telegram_id=%s", (user_id,))
    row = cursor.fetchone()

    if not row or not row[0]:
        await update.message.reply_text(f"⚠️ @{tg_user}, bạn chưa khai báo username X. Hãy dùng lệnh /setx <username_X>.")
    else:
        await update.message.reply_text(f"✅ @{tg_user}, bạn đã setx với username: @{row[0]}")

# 📥 /setx
async def set_x_username(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Khai báo hoặc đổi username X"""
    if not context.args:
        await update.message.reply_text("⚠️ Dùng: /setx <username_X>")
        return

    x_user = context.args[0].lstrip("@").strip()
    tg_id = update.message.from_user.id
    tg_username = update.message.from_user.username

    cursor.execute("""
        INSERT INTO user_profiles (telegram_id, telegram_username, x_username)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE
            telegram_username = VALUES(telegram_username),
            x_username = VALUES(x_username)
    """, (tg_id, tg_username, x_user))
    db.commit()

    await update.message.reply_text(f"✅ Đã lưu X username: @{x_user}")


# 📋 /setxlist
async def setx_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Xem danh sách mọi người đã setx"""
    cursor.execute("SELECT telegram_username, x_username FROM user_profiles ORDER BY telegram_id ASC")
    results = cursor.fetchall()

    if not results:
        await update.message.reply_text("⚠️ Hiện chưa có ai khai báo username X.")
        return

    msg = "📋 Danh sách đã /setx:\n\n"
    for i, (tele_user, x_user) in enumerate(results, 1):
        tele_user = tele_user or "Ẩn danh"
        msg += f"{i}. Telegram: @{tele_user} → X: @{x_user}\n"

    await update.message.reply_text(msg)


# 📋 /mylinks
async def my_links(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Xem link mình đã gửi hôm nay"""
    user_id = update.message.from_user.id
    today_str = date.today().strftime("%Y-%m-%d")

    cursor.execute("SELECT id, link, shift_id FROM links WHERE user_id=%s AND DATE(created_at)=%s ORDER BY id ASC",
                   (user_id, today_str))
    results = cursor.fetchall()

    if not results:
        await update.message.reply_text("⚠️ Bạn chưa gửi link nào hôm nay.")
        return

    msg = "📌 Link bạn đã gửi hôm nay:\n\n"
    for i, (lid, link, shift_id) in enumerate(results, 1):
        msg += f"{i}. {link} 👉 ID: {lid}\n"
    msg += "\n✏️ Muốn sửa: /editlink <ID> <link_mới>"

    await update.message.reply_text(msg)


# ✏️ /editlink
async def edit_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Sửa link đã gửi (user sửa link của mình, admin sửa link của bất kỳ user)"""
    message = update.effective_message
    user = update.effective_user
    if not message or not user:
        return

    user_id = user.id

    # admin sửa link cho người khác
    if user_id in ADMIN_IDS and len(context.args) >= 3:
        target_x_username = context.args[0].lstrip("@")
        old_link, new_link = context.args[1], context.args[2]

        cursor.execute("SELECT telegram_id FROM user_profiles WHERE x_username=%s", (target_x_username,))
        row = cursor.fetchone()
        if not row:
            await message.reply_text(f"❌ Không tìm thấy user @{target_x_username}")
            return
        target_user_id = row[0]

    # user tự sửa link của mình
    else:
        if len(context.args) < 2:
            await message.reply_text("⚠️ Dùng: /editlink <link_cũ> <link_mới>")
            return
        target_user_id = user_id
        old_link, new_link = context.args[0], context.args[1]

    # chuẩn hóa link
    old_link_clean = old_link.split("?")[0].split("#")[0]
    new_link_clean = new_link.split("?")[0].split("#")[0]

    if not re.match(r'https?://\S+', new_link_clean):
        await message.reply_text("❌ Link mới không hợp lệ.")
        return

    cursor.execute("SELECT id FROM links WHERE user_id=%s AND link=%s ORDER BY id DESC LIMIT 1",
                   (target_user_id, old_link_clean))
    row = cursor.fetchone()
    if not row:
        await message.reply_text("⚠️ Không tìm thấy link cũ.")
        return

    link_id = row[0]
    cursor.execute("UPDATE links SET link=%s WHERE id=%s", (new_link_clean, link_id))
    db.commit()

    await message.reply_text(f"✅ Đã sửa link thành công!\n🔗 {new_link_clean}")
