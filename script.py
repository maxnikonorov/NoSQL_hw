from pymongo import MongoClient
from datetime import datetime, timedelta
from pprint import pprint
import os
import json

# Подключение к MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["my_database"]
collection = db["user_events"]
archived_col = db["archived_users"]

# Создаем папку для хранения репортов
reports_dir = "archiving_reports"
if not os.path.exists(reports_dir):
    os.makedirs(reports_dir)

# Создаем переменные с датами
now = datetime.now()
reg_30_days = now - timedelta(days=30)
activity_14_days = now - timedelta(days=14)

# Сохраним юзеров которые не активничали более 14 дней и с регистрацией более 30 дней
# в список словарей ($lt - lessthen - меньше чем)
users_in_archive = list(collection.find(
    {"user_info.registration_date": {"$lt": reg_30_days},
     "event_time": {"$lt": activity_14_days}},
     ))

# создаем переменные для будущего репорта
archived_count = 0
archive_ids = []
# Если есть в списке данные то:
if users_in_archive:
    # Вставляем данные в коллекцию archived_col
    archived_col.insert_many(users_in_archive)

    # Вытащим user_id в список для удаления старых данных по user_id
    ids_to_delete = [doc["user_id"] for doc in users_in_archive]
    # Сохраним user_id в список для репорта в строковом формате
    archive_ids = [str(id) for id in ids_to_delete]
    # Удаляем из collection старые данные по user_id
    collection.delete_many({"user_id": {"$in": ids_to_delete}})

    archived_count = len(users_in_archive)


# Создаем репорт в JSON формате
report = {
    "date": now.strftime("%Y-%m-%d"),
    "archived_users_count": archived_count,
    "archived_users_id": archive_ids
}

# Сохраним репорт JSON формате
report_path = os.path.join(reports_dir, f"report_{now.strftime('%Y-%m-%d')}.json")
with open(report_path, "w", encoding="utf-8") as f:
    json.dump(report, f)

# Выведим в консоль что сохранили
pprint(report)
