import random
import asyncio
from telegram import Update
from telegram.ext import ContextTypes
from db import cursor
from config import ADMIN_IDS


# 🎁 /raffle <số_người_thắng>
async def raffle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Bốc thăm ngẫu nhiên"""
    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("⛔ Chỉ admin mới được chơi game này.")
        return

    cursor.execute("SELECT telegram_username, x_username FROM user_profiles")
    users = cursor.fetchall()

    if not users:
        await update.message.reply_text("⚠️ Chưa có ai dùng /setx.")
        return

    winners_count = 1
    if context.args and context.args[0].isdigit():
        winners_count = int(context.args[0])

    if winners_count > len(users):
        winners_count = len(users)

    winners = random.sample(users, winners_count)

    msg = f"🎉 Raffle kết quả ({winners_count} người thắng):\n\n"
    for i, (tele_user, x_user) in enumerate(winners, 1):
        tele_display = f"@{tele_user}" if tele_user else "(Ẩn danh)"
        msg += f"{i}. Telegram: {tele_display} → X: @{x_user}\n"

    await update.message.reply_text(msg)


# ⚔️ /battle
async def battle_raffle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Battle royale: loại dần cho đến còn 1 người"""
    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("⛔ Chỉ admin mới được chơi game này.")
        return

    cursor.execute("SELECT telegram_username, x_username FROM user_profiles")
    users = cursor.fetchall()

    if len(users) < 2:
        await update.message.reply_text("⚠️ Cần ít nhất 2 người để battle.")
        return

    players = [f"@{u[0] or 'Ẩn danh'} (X: @{u[1]})" for u in users]
    await update.message.reply_text("⚔️ BATTLE ROYALE START!\nChuẩn bị...")

    round_num = 1
    while len(players) > 1:
        p1, p2 = random.sample(players, 2)
        winner = random.choice([p1, p2])
        loser = p2 if winner == p1 else p1

        msg = (
            f"🔥 Round {round_num}\n"
            f"{p1} 🆚 {p2}\n"
            f"👉 Winner: {winner}\n"
            f"❌ Loại: {loser}"
        )
        await update.message.reply_text(msg)

        players.remove(loser)
        round_num += 1
        await asyncio.sleep(5)  # delay 5 giây mỗi round

    await update.message.reply_text(f"🏆 CHAMPION: {players[0]} 🎉")


# 🧟 /zombie
funny_reasons = [
    "bị Zombie cắn khi đang ăn 🍗",
    "ngủ quên 😴 và tỉnh dậy đã hóa Zombie",
    "đi nhà vệ sinh 🚽 rồi biến mất… trở lại thành Zombie",
    "bị trượt chân ngã xuống cống 🕳️ và bò lên như Zombie",
    "đang uống trà sữa 🧋 thì bị Zombie tấn công",
    "đang lướt TikTok 📱 thì bị nhiễm lúc nào không biết",
    "đang đi chéo link trên X 🐦 thì bị Zombie cắn",
    "đang hẹn hò 💘 thì đối phương là Zombie",
    "đang chơi game 🎮 thì lag quá, load lại thành Zombie",
    "đang ăn phở 🍜 thì bị lây",
    "đang nghe nhạc 🎶 thì Zombie xuất hiện",
    "đang học bài 📚 thì ngủ gật, tỉnh dậy thành Zombie",
    "đang đi mua crypto 💰 thì sàn nổ 💥 → Zombie",
    "đang chạy Grab 🛵 thì chở phải Zombie",
    "đang xem phim kinh dị 🎬 thì nhập vai quá đà → Zombie",
    "bị chó sủa 🐶 dọa cho té xỉu, tỉnh dậy thành Zombie",
    "đang chơi Liên Minh ⚔️ feed quá → team report → Zombie",
    "đang uống bia 🍺 thì bạn nhậu là Zombie",
    "đang tắm 🛁 thì Zombie gõ cửa",
    "đang soi gương 🪞 thì thấy Zombie trong đó",
    "đang nấu ăn 🍳 thì cho nhầm gia vị… Zombie Powder",
    "đang xem livestream 🔴 thì streamer là Zombie",
    "đang tập gym 💪 thì Zombie nâng tạ hộ",
    "đang bơi 🏊 thì Zombie kéo xuống nước",
    "đang tập yoga 🧘 thì huấn luyện viên là Zombie",
    "đang đi karaoke 🎤 thì bạn hát dở quá → Zombie nổi giận",
    "đang order Shopee 📦 thì shipper là Zombie",
    "đang chơi bida 🎱 thì bi biến thành đầu Zombie",
    "đang cắt tóc ✂️ thì thợ cắt là Zombie",
    "đang đi lễ chùa 🛕 thì nghe kinh Zombie",
    "đang ngủ trong lều 🏕️ thì Zombie chui vào",
    "đang thổi nến sinh nhật 🎂 thì nến hóa Zombie",
    "đang xem bóng đá ⚽ thì trọng tài là Zombie",
    "đang học online 💻 thì thầy giáo là Zombie",
    "đang code 👨‍💻 thì bug hóa Zombie",
    "đang chat Telegram 💬 thì bot trả lời là Zombie",
    "đang đi siêu thị 🛒 thì quầy thu ngân là Zombie",
    "đang cắm sạc 🔌 thì điện giật biến thành Zombie",
    "đang ăn kem 🍦 thì Zombie liếm chung",
    "đang uống cafe ☕ thì quán cafe là ổ Zombie",
    "đang đá cầu 🥎 thì quả cầu là não Zombie",
    "đang mua vé xem phim 🎟️ thì nhân viên là Zombie",
    "đang đi ngủ trưa 🌙 thì Zombie chui dưới gầm giường",
    "đang chơi cờ vua ♟️ thì đối thủ là Zombie",
    "đang học tiếng Anh 📖 thì giáo viên phát âm 'Zombie'",
    "đang đi tàu điện 🚆 thì toa bị chiếm bởi Zombie",
    "đang soi sao ✨ thì thấy chòm sao Zombie",
    "đang livestream TikTok 📺 thì viewer spam toàn Zombie",
    "đang chạy bộ 🏃 thì bị Zombie đuổi kịp",
    "vì… lý do bí ẩn 👻"
]

async def zombie_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Zombie Apocalypse vui nhộn"""
    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("⛔ Chỉ admin mới được chơi game này.")
        return

    asyncio.create_task(run_zombie_game(update, context))


async def run_zombie_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cursor.execute("SELECT x_username FROM user_profiles")
    users = [u[0] for u in cursor.fetchall()]

    if len(users) < 4:
        await update.message.reply_text("⚠️ Cần ít nhất 4 người để chơi Zombie Apocalypse.")
        return

    alive = users[:]
    round_num = 1

    # chọn ngẫu nhiên 1 người đầu tiên thành zombie
    first_zombie = random.choice(alive)
    alive.remove(first_zombie)
    reason = random.choice(funny_reasons)

    await update.message.reply_text(
        f"🧟 Zombie Apocalypse bắt đầu!\n"
        f"👥 Người chơi: {', '.join('@'+u for u in users)}\n\n"
        f"☣️ @{first_zombie} {reason} → trở thành Zombie đầu tiên!"
    )

    while len(alive) > 1:
        await asyncio.sleep(5)  # delay 5s mỗi round

        # random 2–3 người nếu còn >3 alive, ngược lại thì chỉ chọn 1
        kill_count = min(len(alive) - 1, random.randint(2, 3)) if len(alive) > 3 else 1
        infected = random.sample(alive, kill_count)

        logs = []
        for victim in infected:
            alive.remove(victim)
            reason = random.choice(funny_reasons)
            logs.append(f"☣️ @{victim} {reason}")

        log_msg = f"⚔️ Round {round_num}:\n" + "\n".join(logs)
        log_msg += f"\n\n💪 Người còn sống: {', '.join('@'+a for a in alive)}"

        await update.message.reply_text(log_msg)
        round_num += 1

    # kết thúc khi còn 1 survivor
    winner = alive[0]
    await update.message.reply_text(f"🏆 Survivor duy nhất: @{winner} 🎉")
