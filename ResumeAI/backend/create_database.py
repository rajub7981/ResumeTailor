"""Creates the MySQL database named in .env (run once, before migrate)."""
import pymysql

from resumeai.env import env

connection = pymysql.connect(host=env("DB_HOST", "127.0.0.1"), port=int(env("DB_PORT", "3306")),
                             user=env("DB_USER", "root"), password=env("DB_PASSWORD", ""))
with connection.cursor() as cursor:
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{env('DB_NAME', 'resumeai')}` "
                   "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
connection.close()
print("Database ready.")
