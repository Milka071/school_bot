import sqlite3
import json

conn = sqlite3.connect('school_bot.db')
conn.text_factory = str
cursor = conn.cursor()

data = {}
for table in ['class_groups', 'users', 'schedules', 'homeworks']:
    cursor.execute(f'SELECT * FROM {table}')
    rows = cursor.fetchall()
    cursor.execute(f'PRAGMA table_info({table})')
    columns = [col[1] for col in cursor.fetchall()]
    data[table] = {'columns': columns, 'rows': rows}

with open('db_export.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

conn.close()
print("Exported to db_export.json")