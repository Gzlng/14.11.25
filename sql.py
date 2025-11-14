import sqlite3

conn = sqlite3.connect('my_database.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    name TEXT,
    age INTEGER
)
''')
# Добавляем одного пользователя
cursor.execute("INSERT INTO users (name, age) VALUES (?, ?)", ("Анна", 25))

# Добавляем одного пользователя
cursor.execute("INSERT INTO users (name, age) VALUES (?, ?)", ("Анна", 25))

# Добавляем нескольких пользователей сразу
users = [
    ("Иван", 30),
    ("Мария", 22),
    ("Петр", 35)
]
cursor.executemany("INSERT INTO users (name, age) VALUES (?, ?)", users)

# Сохраняем изменения
conn.commit()
cursor.execute("SELECT * FROM users")
all_users = cursor.fetchall()
print(all_users)