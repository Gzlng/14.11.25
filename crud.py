import sqlite3
from typing import List, Dict, Any

class DatabaseCRUD:
    def __init__(self, db_name: str = "test.db"):
        self.db_name = db_name
        self.connection = None
        self.cursor = None
    
    def connect(self):
        """Подключение к базе данных"""
        try:
            self.connection = sqlite3.connect(self.db_name)
            self.cursor = self.connection.cursor()
            print(f"✅ Подключено к базе: {self.db_name}")
        except sqlite3.Error as e:
            print(f"❌ Ошибка подключения: {e}")
    
    def disconnect(self):
        """Закрытие соединения"""
        if self.connection:
            self.connection.close()
            print("✅ Соединение закрыто")
    
    def create_table(self, table_name: str, columns: Dict[str, str]):
        """
        CREATE - Создание таблицы
        columns: {'id': 'INTEGER PRIMARY KEY', 'name': 'TEXT', 'age': 'INTEGER'}
        """
        columns_def = ', '.join([f"{col_name} {col_type}" for col_name, col_type in columns.items()])
        
        query = f"CREATE TABLE IF NOT EXISTS {table_name} ({columns_def})"
        
        try:
            self.cursor.execute(query)
            self.connection.commit()
            print(f"✅ Таблица '{table_name}' создана/уже существует")
        except sqlite3.Error as e:
            print(f"❌ Ошибка создания таблицы: {e}")
    
    # === CREATE операции ===
    def insert_one(self, table_name: str, data: Dict[str, Any]) -> bool:
        """
        CREATE - Добавление одной записи
        """
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        values = tuple(data.values())
        
        query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        
        try:
            self.cursor.execute(query, values)
            self.connection.commit()
            print(f"✅ Запись добавлена в '{table_name}'")
            return True
        except sqlite3.Error as e:
            print(f"❌ Ошибка добавления: {e}")
            return False
    
    def insert_many(self, table_name: str, data_list: List[Dict[str, Any]]) -> bool:
        """
        CREATE - Добавление нескольких записей
        """
        if not data_list:
            return False
        
        columns = ', '.join(data_list[0].keys())
        placeholders = ', '.join(['?' for _ in data_list[0]])
        values = [tuple(data.values()) for data in data_list]
        
        query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        
        try:
            self.cursor.executemany(query, values)
            self.connection.commit()
            print(f"✅ Добавлено {len(data_list)} записей в '{table_name}'")
            return True
        except sqlite3.Error as e:
            print(f"❌ Ошибка массового добавления: {e}")
            return False
    
    # === READ операции ===
    def select_all(self, table_name: str) -> List[tuple]:
        """
        READ - Получение всех записей
        """
        query = f"SELECT * FROM {table_name}"
        
        try:
            self.cursor.execute(query)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"❌ Ошибка чтения: {e}")
            return []
    
    def select_where(self, table_name: str, conditions: Dict[str, Any]) -> List[tuple]:
        """
        READ - Получение записей по условиям
        conditions: {'age': 25, 'city': 'Москва'}
        """
        where_clause = ' AND '.join([f"{key} = ?" for key in conditions.keys()])
        values = tuple(conditions.values())
        
        query = f"SELECT * FROM {table_name} WHERE {where_clause}"
        
        try:
            self.cursor.execute(query, values)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"❌ Ошибка чтения с условиями: {e}")
            return []
    
    def select_by_id(self, table_name: str, record_id: int) -> tuple:
        """
        READ - Получение записи по ID
        """
        query = f"SELECT * FROM {table_name} WHERE id = ?"
        
        try:
            self.cursor.execute(query, (record_id,))
            return self.cursor.fetchone()
        except sqlite3.Error as e:
            print(f"❌ Ошибка чтения по ID: {e}")
            return None
    
    def select_with_columns(self, table_name: str, columns: List[str], conditions: Dict[str, Any] = None) -> List[tuple]:
        """
        READ - Получение конкретных колонок
        """
        columns_str = ', '.join(columns)
        query = f"SELECT {columns_str} FROM {table_name}"
        
        if conditions:
            where_clause = ' AND '.join([f"{key} = ?" for key in conditions.keys()])
            values = tuple(conditions.values())
            query += f" WHERE {where_clause}"
            try:
                self.cursor.execute(query, values)
            except sqlite3.Error as e:
                print(f"❌ Ошибка чтения колонок: {e}")
                return []
        else:
            try:
                self.cursor.execute(query)
            except sqlite3.Error as e:
                print(f"❌ Ошибка чтения колонок: {e}")
                return []
        
        return self.cursor.fetchall()
    
    # === UPDATE операции ===
    def update(self, table_name: str, record_id: int, updates: Dict[str, Any]) -> bool:
        """
        UPDATE - Обновление записи
        """
        set_clause = ', '.join([f"{key} = ?" for key in updates.keys()])
        values = tuple(updates.values()) + (record_id,)
        
        query = f"UPDATE {table_name} SET {set_clause} WHERE id = ?"
        
        try:
            self.cursor.execute(query, values)
            self.connection.commit()
            if self.cursor.rowcount > 0:
                print(f"✅ Запись {record_id} обновлена в '{table_name}'")
                return True
            else:
                print(f"⚠️ Запись {record_id} не найдена")
                return False
        except sqlite3.Error as e:
            print(f"❌ Ошибка обновления: {e}")
            return False
    
    def update_where(self, table_name: str, updates: Dict[str, Any], conditions: Dict[str, Any]) -> bool:
        """
        UPDATE - Обновление записей по условиям
        """
        set_clause = ', '.join([f"{key} = ?" for key in updates.keys()])
        where_clause = ' AND '.join([f"{key} = ?" for key in conditions.keys()])
        
        values = tuple(updates.values()) + tuple(conditions.values())
        
        query = f"UPDATE {table_name} SET {set_clause} WHERE {where_clause}"
        
        try:
            self.cursor.execute(query, values)
            self.connection.commit()
            affected = self.cursor.rowcount
            print(f"✅ Обновлено {affected} записей в '{table_name}'")
            return True
        except sqlite3.Error as e:
            print(f"❌ Ошибка обновления: {e}")
            return False
    
    # === DELETE операции ===
    def delete(self, table_name: str, record_id: int) -> bool:
        """
        DELETE - Удаление записи по ID
        """
        query = f"DELETE FROM {table_name} WHERE id = ?"
        
        try:
            self.cursor.execute(query, (record_id,))
            self.connection.commit()
            if self.cursor.rowcount > 0:
                print(f"✅ Запись {record_id} удалена из '{table_name}'")
                return True
            else:
                print(f"⚠️ Запись {record_id} не найдена")
                return False
        except sqlite3.Error as e:
            print(f"❌ Ошибка удаления: {e}")
            return False
    
    def delete_where(self, table_name: str, conditions: Dict[str, Any]) -> bool:
        """
        DELETE - Удаление записей по условиям
        """
        where_clause = ' AND '.join([f"{key} = ?" for key in conditions.keys()])
        values = tuple(conditions.values())
        
        query = f"DELETE FROM {table_name} WHERE {where_clause}"
        
        try:
            self.cursor.execute(query, values)
            self.connection.commit()
            affected = self.cursor.rowcount
            print(f"✅ Удалено {affected} записей из '{table_name}'")
            return True
        except sqlite3.Error as e:
            print(f"❌ Ошибка удаления: {e}")
            return False
    
    def delete_all(self, table_name: str) -> bool:
        """
        DELETE - Удаление всех записей из таблицы
        """
        query = f"DELETE FROM {table_name}"
        
        try:
            self.cursor.execute(query)
            self.connection.commit()
            print(f"✅ Все записи удалены из '{table_name}'")
            return True
        except sqlite3.Error as e:
            print(f"❌ Ошибка удаления всех записей: {e}")
            return False