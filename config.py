# ====== CONFIG ======
TOKEN = "8107295633:AAGtbh3U3lcLQvLOB4eaXTnu4P1j5XLn9QY"

# Danh sách admin
ADMIN_IDS = [6395248874, 1222342170, 5169454088]

# Cấu hình MySQL
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "123456",
    "database": "linkdb"
}

# Thời gian kiểm tra reports (ngày)
REPORT_WINDOW_DAYS = 7
REPORT_THRESHOLD = 3

# ====== SHIFTS ======
# Định nghĩa 3 ca trong ngày
from datetime import time

SHIFTS = [
    (time(9, 0), time(10, 0)),   # Ca 1
    (time(14, 0), time(15, 0)),  # Ca 2
    (time(19, 0), time(20, 0))   # Ca 3
]
