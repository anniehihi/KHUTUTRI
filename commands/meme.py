from telegram import Update
from telegram.ext import ContextTypes
from db import cursor, db

# 📥 /addmeme <shift> <tên_meme>
async def add_meme(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text("⚠️ Dùng: /addmeme <ca> <tên_meme>")
        return

    shift_id = context.args[0]
    meme_name = " ".join(context.args[1:])

    cursor.execute("INSERT INTO memes (shift_id, meme_name) VALUES (%s, %s)", (shift_id, meme_name))
    db.commit()
    await update.message.reply_text(f"✅ Đã thêm meme cho {shift_id}: {meme_name}")


# 📝 /editmeme <id> <tên_mới>
async def edit_meme(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text("⚠️ Dùng: /editmeme <id> <tên_mới>")
        return

    meme_id = context.args[0]
    new_name = " ".join(context.args[1:])

    cursor.execute("UPDATE memes SET meme_name=%s WHERE id=%s", (new_name, meme_id))
    db.commit()
    await update.message.reply_text(f"✏️ Đã sửa meme ID {meme_id} thành: {new_name}")


# ❌ /delmeme <id>
async def del_meme(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("⚠️ Dùng: /delmeme <id>")
        return

    meme_id = context.args[0]
    cursor.execute("DELETE FROM memes WHERE id=%s", (meme_id,))
    db.commit()
    await update.message.reply_text(f"🗑️ Đã xoá meme ID {meme_id}")


# 📋 /listmeme
async def list_meme(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cursor.execute("SELECT id, shift_id, meme_name, created_at FROM memes ORDER BY id DESC LIMIT 20")
    rows = cursor.fetchall()

    if not rows:
        await update.message.reply_text("⚠️ Chưa có meme nào.")
        return

    msg = "📋 Danh sách meme:\n\n"
    for mid, shift, name, created in rows:
        msg += f"ID: {mid} | {shift} → {name} ({created})\n"

    await update.message.reply_text(msg)
