import sqlite3
import csv
import json
import os

class DataManager:
    def __init__(self):
        self.conn = None
        self.cursor = None
    
    # === SQLite операции ===
    def connect_sqlite(self, db_name='database.db'):
        """Подключиться к SQLite базе"""
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        print(f"✅ Подключены к базе {db_name}")
    
    def create_table(self, table_name, columns):
        """Создать таблицу"""
        columns_str = ', '.join(columns)
        self.cursor.execute(f"CREATE TABLE IF NOT EXISTS {table_name} ({columns_str})")
        self.conn.commit()
        print(f"✅ Таблица {table_name} создана")
    
    def insert_data(self, table_name, data):
        """Добавить данные в таблицу"""
        placeholders = ', '.join(['?' for _ in data])
        columns = ', '.join(data.keys())
        values = tuple(data.values())
        
        self.cursor.execute(f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})", values)
        self.conn.commit()
        print(f"✅ Данные добавлены в {table_name}")
    
    def select_all(self, table_name):
        """Прочитать все данные из таблицы"""
        self.cursor.execute(f"SELECT * FROM {table_name}")
        return self.cursor.fetchall()
    
    def close_sqlite(self):
        """Закрыть соединение с SQLite"""
        if self.conn:
            self.conn.close()
            print("✅ Соединение с базой закрыто")
    
    # === CSV операции ===
    def save_to_csv(self, data, filename):
        """Сохранить данные в CSV файл"""
        if not data:
            print("❌ Нет данных для сохранения")
            return
        
        with open(filename, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            # Записываем заголовки (ключи первого элемента)
            writer.writerow(data[0].keys())
            # Записываем данные
            for row in data:
                writer.writerow(row.values())
        print(f"✅ Данные сохранены в {filename}")
    
    def load_from_csv(self, filename):
        """Загрузить данные из CSV файла"""
        if not os.path.exists(filename):
            print(f"❌ Файл {filename} не найден")
            return []
        
        with open(filename, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            data = [row for row in reader]
        print(f"✅ Данные загружены из {filename}")
        return data
    
    # === JSON операции ===
    def save_to_json(self, data, filename):
        """Сохранить данные в JSON файл"""
        with open(filename, 'w', encoding='utf-8') as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
        print(f"✅ Данные сохранены в {filename}")
    
    def load_from_json(self, filename):
        """Загрузить данные из JSON файла"""
        if not os.path.exists(filename):
            print(f"❌ Файл {filename} не найден")
            return []
        
        with open(filename, 'r', encoding='utf-8') as file:
            data = json.load(file)
        print(f"✅ Данные загружены из {filename}")
        return data
    
    # === Конвертация между форматами ===
    def csv_to_sqlite(self, csv_file, table_name):
        """Импортировать CSV в SQLite"""
        data = self.load_from_csv(csv_file)
        if not data:
            return
        
        # Создаём таблицу на основе CSV заголовков
        columns = [f"{key} TEXT" for key in data[0].keys()]
        self.create_table(table_name, columns)
        
        # Добавляем данные
        for row in data:
            self.insert_data(table_name, row)
    
    def sqlite_to_csv(self, table_name, csv_file):
        """Экспортировать SQLite в CSV"""
        data_dict = []
        rows = self.select_all(table_name)
        
        # Получаем названия колонок
        self.cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [column[1] for column in self.cursor.fetchall()]
        
        # Преобразуем в словари
        for row in rows:
            data_dict.append(dict(zip(columns, row)))
        
        self.save_to_csv(data_dict, csv_file)

# Создаём менеджер
dm = DataManager()

# Работа с SQLite
dm.connect_sqlite('test.db')
dm.create_table('users', ['id INTEGER PRIMARY KEY', 'name TEXT', 'age INTEGER'])

# Добавляем данные
dm.insert_data('users', {'name': 'Анна', 'age': '25'})
dm.insert_data('users', {'name': 'Иван', 'age': '30'})

# Читаем данные
users = dm.select_all('users')
print("👥 Пользователи в базе:")
for user in users:
    print(user)

# Сохраняем в CSV
sample_data = [
    {'name': 'Мария', 'age': '22', 'city': 'Москва'},
    {'name': 'Петр', 'age': '35', 'city': 'СПб'}
]
dm.save_to_csv(sample_data, 'users.csv')

# Сохраняем в JSON
dm.save_to_json(sample_data, 'users.json')

# Конвертируем между форматами
dm.csv_to_sqlite('users.csv', 'csv_imported_users')
dm.sqlite_to_csv('users', 'exported_users.csv')

# Закрываем соединение
dm.close_sqlite()