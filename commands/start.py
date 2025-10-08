from telegram import Update
from telegram.ext import ContextTypes

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Lệnh /start: gửi hướng dẫn chi tiết"""
    m = update.effective_message
    guide = (
        "👋 **Chào mừng đến Bot Chéo X**\n"
        "Bot giúp quản lý gửi link, theo ca & kiểm soát chéo. Đọc kỹ để dùng đúng luật nhé!\n\n"

        "⚡ **Bắt đầu nhanh**\n"
        "1) Dùng: `/setx <username_X>`  → khai báo username X (ví dụ: `/setx purrnekoo`).\n"
        "2) Tới khung giờ cho phép, gửi link: `/post <link>`.\n"
        "3) Xem link trong ca: `/shift 1|2|3`  • Xem link của mình: `/mylinks`.\n\n"

        "⏰ **Khung giờ gửi link (mỗi ngày)**\n"
        "• Ca 1: 09:00–10:00  • Ca 2: 14:00–15:00  • Ca 3: 19:00–20:00\n"
        "• Mỗi ca tối đa **30 link**. Mỗi người **1 link/ca**. Mỗi ngày **2 link/người**.\n"
        "• Link phải bắt đầu bằng http/https. Bot sẽ tự xoá phần `?` và `#` ở cuối link.\n\n"

        "🧰 **Các lệnh chính**\n"
        "• `/setx <username_X>`  — Khai báo/đổi username X.\n"
        "• `/setxlist` — Danh sách mọi người đã setx.\n"
        "• `/post <link>` — Gửi link trong ca hiện tại.\n"
        "• `/shift 1|2|3` — Xem tất cả link trong ca hôm nay (có file .txt tải về).\n"
        "• `/list` — 30 link mới nhất.\n"
        "• `/mylinks` — Xem link mình đã gửi **hôm nay**.\n"
        "• `/editlink <link_cũ> <link_mới>` — Sửa link bạn đã gửi.\n"
        "  ⤷ Admin có thể sửa cho bất kỳ user: `/editlink <x_username> <link_cũ> <link_mới>`\n"
        "• `/var <user1> <user2> ...` — Report người **chưa trả chéo** trong **ngày** (dùng username X, có thể cách nhau bởi khoảng trắng hoặc dấu phẩy).\n"
        "• `/ghostban <username_X>` — Kiểm tra trạng thái shadowban.\n\n"

        "🎮 **Mini-games (Admin)**\n"
        "• `/raffle <n>` — Bốc thăm ngẫu nhiên trong người đã setx (mặc định 1 người thắng).\n"
        "• `/battle` — Đấu loại vui (log theo vòng).\n"
        "• `/zombie` — Zombie Apocalypse (loại dần mỗi 5s). \n"
        "  ⤷ Có thể giới hạn tham gia chỉ những người đã chat ≥100 tin (nếu bạn đã bật đếm tin nhắn).\n\n"

        "💡 **Mẹo & Lưu ý**\n"
        "• Chỉ hoạt động trong khung giờ hợp lệ; ngoài giờ sẽ bị từ chối.\n"
        "• Nếu thấy báo: *“Bạn bị block hôm nay”* → bạn đã vượt ngưỡng report gần đây.\n"
        "• Nếu *“Đã đủ 30 link”* hoặc *“Bạn đã gửi 1 link/ca”* → hãy chờ ca khác.\n"
        "• Sửa nhầm link: dùng `/mylinks` để xem link & `/editlink` để sửa.\n\n"

        "❓ **Ví dụ nhanh**\n"
        "• `/setx purrnekoo`\n"
        "• `/post https://x.com/user/status/1234567890?s=46`  → bot sẽ lưu thành `https://x.com/user/status/1234567890`\n"
        "• `/var userA userB userC`\n"
        "• Admin: `/editlink userA https://x.com/old/1 https://x.com/new/1`\n\n"

        "📞 Cần hỗ trợ thêm? Gõ `/help` để xem lại hướng dẫn này."
    )
    await m.reply_text(guide, disable_web_page_preview=True, parse_mode="Markdown")

# alias cho /help
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)
