# database.py
import mysql.connector
from config import DB_CONFIG

# Tạo kết nối tới MySQL
db = mysql.connector.connect(**DB_CONFIG)
cursor = db.cursor(buffered=True, dictionary=False)
