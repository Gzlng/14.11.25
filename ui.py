import sqlite3
import json
import csv
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from datetime import datetime

class SQLiteManager:
    def __init__(self):
        self.conn = None
        self.current_db = None
        
    def connect(self, db_path):
        """Подключение к базе данных"""
        try:
            self.conn = sqlite3.connect(db_path)
            self.current_db = db_path
            return True, "Успешно подключено к базе данных"
        except Exception as e:
            return False, f"Ошибка подключения: {str(e)}"
    
    def disconnect(self):
        """Отключение от базы данных"""
        if self.conn:
            self.conn.close()
            self.conn = None
            self.current_db = None
    
    def execute_query(self, query):
        """Выполнение SQL запроса"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(query)
            
            if query.strip().upper().startswith('SELECT'):
                results = cursor.fetchall()
                columns = [description[0] for description in cursor.description]
                return True, results, columns
            else:
                self.conn.commit()
                return True, f"Запрос выполнен успешно. Затронуто строк: {cursor.rowcount}", None
                
        except Exception as e:
            return False, f"Ошибка выполнения запроса: {str(e)}", None
    
    def get_tables(self):
        """Получение списка таблиц"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [table[0] for table in cursor.fetchall()]
            return True, tables
        except Exception as e:
            return False, f"Ошибка получения таблиц: {str(e)}"
    
    def get_table_data(self, table_name):
        """Получение данных из таблицы"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(f"SELECT * FROM {table_name};")
            data = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            return True, data, columns
        except Exception as e:
            return False, f"Ошибка получения данных: {str(e)}", None
    
    def import_csv(self, csv_file, table_name):
        """Импорт данных из CSV"""
        try:
            with open(csv_file, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                headers = next(reader)
                
                # Создание таблицы
                create_table_sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({', '.join([f'{header} TEXT' for header in headers])});"
                self.execute_query(create_table_sql)
                
                # Вставка данных
                placeholders = ', '.join(['?' for _ in headers])
                insert_sql = f"INSERT INTO {table_name} ({', '.join(headers)}) VALUES ({placeholders})"
                
                cursor = self.conn.cursor()
                cursor.executemany(insert_sql, reader)
                self.conn.commit()
                
                return True, f"Импортировано {cursor.rowcount} строк из CSV"
                
        except Exception as e:
            return False, f"Ошибка импорта CSV: {str(e)}"
    
    def export_csv(self, table_name, csv_file):
        """Экспорт данных в CSV"""
        try:
            success, data, columns = self.get_table_data(table_name)
            if not success:
                return False, data
            
            with open(csv_file, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(columns)
                writer.writerows(data)
            
            return True, f"Экспортировано {len(data)} строк в CSV"
            
        except Exception as e:
            return False, f"Ошибка экспорта CSV: {str(e)}"
    
    def import_json(self, json_file, table_name):
        """Импорт данных из JSON"""
        try:
            with open(json_file, 'r', encoding='utf-8') as file:
                data = json.load(file)
            
            if not data:
                return False, "JSON файл пуст"
            
            # Определение структуры данных
            if isinstance(data, list) and len(data) > 0:
                first_item = data[0]
                if isinstance(first_item, dict):
                    columns = list(first_item.keys())
                else:
                    return False, "Неподдерживаемый формат JSON"
            else:
                return False, "Неподдерживаемый формат JSON"
            
            # Создание таблицы
            create_table_sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({', '.join([f'{col} TEXT' for col in columns])});"
            self.execute_query(create_table_sql)
            
            # Вставка данных
            placeholders = ', '.join(['?' for _ in columns])
            insert_sql = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"
            
            cursor = self.conn.cursor()
            for item in data:
                values = [str(item.get(col, '')) for col in columns]
                cursor.execute(insert_sql, values)
            
            self.conn.commit()
            return True, f"Импортировано {len(data)} строк из JSON"
            
        except Exception as e:
            return False, f"Ошибка импорта JSON: {str(e)}"
    
    def export_json(self, table_name, json_file):
        """Экспорт данных в JSON"""
        try:
            success, data, columns = self.get_table_data(table_name)
            if not success:
                return False, data
            
            result = []
            for row in data:
                result.append(dict(zip(columns, row)))
            
            with open(json_file, 'w', encoding='utf-8') as file:
                json.dump(result, file, indent=2, ensure_ascii=False)
            
            return True, f"Экспортировано {len(data)} строк в JSON"
            
        except Exception as e:
            return False, f"Ошибка экспорта JSON: {str(e)}"


class DatabaseGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("SQLite Database Manager")
        self.root.geometry("1200x700")
        
        self.db_manager = SQLiteManager()
        self.setup_ui()
    
    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Конфигурация весов строк и столбцов
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Панель подключения к БД
        conn_frame = ttk.LabelFrame(main_frame, text="Подключение к базе данных", padding="5")
        conn_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(conn_frame, text="Открыть базу данных", 
                  command=self.open_database).grid(row=0, column=0, padx=(0, 10))
        ttk.Button(conn_frame, text="Создать новую базу", 
                  command=self.create_database).grid(row=0, column=1, padx=(0, 10))
        ttk.Button(conn_frame, text="Отключиться", 
                  command=self.disconnect_database).grid(row=0, column=2)
        
        self.db_status = ttk.Label(conn_frame, text="Не подключено")
        self.db_status.grid(row=0, column=3, padx=(20, 0))
        
        # Панель таблиц
        tables_frame = ttk.LabelFrame(main_frame, text="Таблицы", padding="5")
        tables_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        tables_frame.columnconfigure(0, weight=1)
        
        self.tables_listbox = tk.Listbox(tables_frame, height=6)
        self.tables_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.tables_listbox.bind('<<ListboxSelect>>', self.on_table_select)
        
        tables_buttons_frame = ttk.Frame(tables_frame)
        tables_buttons_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
        
        ttk.Button(tables_buttons_frame, text="Обновить", 
                  command=self.refresh_tables).grid(row=0, column=0, padx=(0, 5))
        ttk.Button(tables_buttons_frame, text="Создать таблицу", 
                  command=self.create_table).grid(row=0, column=1, padx=(0, 5))
        ttk.Button(tables_buttons_frame, text="Удалить таблицу", 
                  command=self.delete_table).grid(row=0, column=2)
        
        # Панель импорта/экспорта
        import_export_frame = ttk.LabelFrame(main_frame, text="Импорт/Экспорт", padding="5")
        import_export_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), 
                                padx=(10, 0), pady=(0, 10))
        
        ttk.Button(import_export_frame, text="Импорт CSV", 
                  command=self.import_csv).grid(row=0, column=0, padx=(0, 5), pady=2)
        ttk.Button(import_export_frame, text="Экспорт CSV", 
                  command=self.export_csv).grid(row=0, column=1, padx=(0, 5), pady=2)
        ttk.Button(import_export_frame, text="Импорт JSON", 
                  command=self.import_json).grid(row=1, column=0, padx=(0, 5), pady=2)
        ttk.Button(import_export_frame, text="Экспорт JSON", 
                  command=self.export_json).grid(row=1, column=1, padx=(0, 5), pady=2)
        
        # Панель SQL запросов
        sql_frame = ttk.LabelFrame(main_frame, text="SQL Запросы", padding="5")
        sql_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        sql_frame.columnconfigure(0, weight=1)
        sql_frame.rowconfigure(0, weight=1)
        sql_frame.rowconfigure(2, weight=1)
        
        self.sql_text = scrolledtext.ScrolledText(sql_frame, height=8)
        self.sql_text.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 5))
        
        sql_buttons_frame = ttk.Frame(sql_frame)
        sql_buttons_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 5))
        
        ttk.Button(sql_buttons_frame, text="Выполнить запрос", 
                  command=self.execute_sql).grid(row=0, column=0, padx=(0, 5))
        ttk.Button(sql_buttons_frame, text="Очистить", 
                  command=self.clear_sql).grid(row=0, column=1, padx=(0, 5))
        
        # Панель результатов
        results_frame = ttk.LabelFrame(main_frame, text="Результаты", padding="5")
        results_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        # Treeview для отображения табличных данных
        self.results_tree = ttk.Treeview(results_frame)
        self.results_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbar для Treeview
        scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=self.results_tree.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.results_tree.configure(yscrollcommand=scrollbar.set)
        
        # Текстовое поле для сообщений
        self.message_text = scrolledtext.ScrolledText(results_frame, height=4)
        self.message_text.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(5, 0))
    
    def log_message(self, message):
        """Добавление сообщения в лог"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.message_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.message_text.see(tk.END)
    
    def open_database(self):
        """Открытие базы данных"""
        db_path = filedialog.askopenfilename(
            title="Выберите файл базы данных",
            filetypes=[("SQLite databases", "*.db"), ("SQLite databases", "*.sqlite"), ("All files", "*.*")]
        )
        
        if db_path:
            success, message = self.db_manager.connect(db_path)
            if success:
                self.db_status.config(text=f"Подключено: {os.path.basename(db_path)}")
                self.log_message(message)
                self.refresh_tables()
            else:
                messagebox.showerror("Ошибка", message)
    
    def create_database(self):
        """Создание новой базы данных"""
        db_path = filedialog.asksaveasfilename(
            title="Создать новую базу данных",
            defaultextension=".db",
            filetypes=[("SQLite databases", "*.db"), ("All files", "*.*")]
        )
        
        if db_path:
            success, message = self.db_manager.connect(db_path)
            if success:
                self.db_status.config(text=f"Создано: {os.path.basename(db_path)}")
                self.log_message(message)
                self.refresh_tables()
            else:
                messagebox.showerror("Ошибка", message)
    
    def disconnect_database(self):
        """Отключение от базы данных"""
        self.db_manager.disconnect()
        self.db_status.config(text="Не подключено")
        self.tables_listbox.delete(0, tk.END)
        self.clear_results()
        self.log_message("Отключено от базы данных")
    
    def refresh_tables(self):
        """Обновление списка таблиц"""
        if self.db_manager.conn:
            success, tables = self.db_manager.get_tables()
            if success:
                self.tables_listbox.delete(0, tk.END)
                for table in tables:
                    self.tables_listbox.insert(tk.END, table)
                self.log_message(f"Загружено {len(tables)} таблиц")
            else:
                messagebox.showerror("Ошибка", tables)
        else:
            messagebox.showwarning("Предупреждение", "Сначала подключитесь к базе данных")
    
    def on_table_select(self, event):
        """Обработчик выбора таблицы"""
        if self.tables_listbox.curselection():
            table_name = self.tables_listbox.get(self.tables_listbox.curselection()[0])
            self.show_table_data(table_name)
    
    def show_table_data(self, table_name):
        """Отображение данных таблицы"""
        success, data, columns = self.db_manager.get_table_data(table_name)
        if success:
            self.display_results(data, columns)
            self.log_message(f"Загружено {len(data)} строк из таблицы '{table_name}'")
        else:
            messagebox.showerror("Ошибка", data)
    
    def display_results(self, data, columns):
        """Отображение результатов в Treeview"""
        # Очистка предыдущих данных
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # Настройка колонок
        self.results_tree["columns"] = columns
        self.results_tree.column("#0", width=0, stretch=tk.NO)
        
        for col in columns:
            self.results_tree.column(col, anchor=tk.W, width=100)
            self.results_tree.heading(col, text=col, anchor=tk.W)
        
        # Добавление данных
        for i, row in enumerate(data):
            self.results_tree.insert("", tk.END, text=i, values=row)
    
    def clear_results(self):
        """Очистка результатов"""
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
    
    def execute_sql(self):
        """Выполнение SQL запроса"""
        if not self.db_manager.conn:
            messagebox.showwarning("Предупреждение", "Сначала подключитесь к базе данных")
            return
        
        query = self.sql_text.get("1.0", tk.END).strip()
        if not query:
            messagebox.showwarning("Предупреждение", "Введите SQL запрос")
            return
        
        success, result, columns = self.db_manager.execute_query(query)
        
        if success:
            if isinstance(result, list):  # SELECT запрос
                self.display_results(result, columns)
                self.log_message(f"Запрос выполнен. Получено {len(result)} строк")
            else:  # Другие запросы
                self.clear_results()
                self.log_message(result)
        else:
            messagebox.showerror("Ошибка", result)
    
    def clear_sql(self):
        """Очистка SQL редактора"""
        self.sql_text.delete("1.0", tk.END)
    
    def create_table(self):
        """Создание новой таблицы"""
        if not self.db_manager.conn:
            messagebox.showwarning("Предупреждение", "Сначала подключитесь к базе данных")
            return
        
        # Диалог для ввода имени таблицы и структуры
        dialog = tk.Toplevel(self.root)
        dialog.title("Создать таблицу")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Имя таблицы:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        table_name_entry = ttk.Entry(dialog, width=30)
        table_name_entry.grid(row=0, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        ttk.Label(dialog, text="Структура (столбец тип, ...):").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        structure_text = scrolledtext.ScrolledText(dialog, height=8)
        structure_text.grid(row=2, column=0, columnspan=2, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        def create():
            table_name = table_name_entry.get().strip()
            structure = structure_text.get("1.0", tk.END).strip()
            
            if not table_name or not structure:
                messagebox.showwarning("Предупреждение", "Заполните все поля")
                return
            
            query = f"CREATE TABLE {table_name} ({structure})"
            success, result, _ = self.db_manager.execute_query(query)
            
            if success:
                self.log_message(f"Таблица '{table_name}' создана успешно")
                self.refresh_tables()
                dialog.destroy()
            else:
                messagebox.showerror("Ошибка", result)
        
        ttk.Button(dialog, text="Создать", command=create).grid(row=3, column=0, columnspan=2, pady=10)
        dialog.columnconfigure(1, weight=1)
        dialog.rowconfigure(2, weight=1)
    
    def delete_table(self):
        """Удаление таблицы"""
        if not self.tables_listbox.curselection():
            messagebox.showwarning("Предупреждение", "Выберите таблицу для удаления")
            return
        
        table_name = self.tables_listbox.get(self.tables_listbox.curselection()[0])
        
        if messagebox.askyesno("Подтверждение", f"Вы уверены, что хотите удалить таблицу '{table_name}'?"):
            query = f"DROP TABLE {table_name}"
            success, result, _ = self.db_manager.execute_query(query)
            
            if success:
                self.log_message(f"Таблица '{table_name}' удалена")
                self.refresh_tables()
                self.clear_results()
            else:
                messagebox.showerror("Ошибка", result)
    
    def import_csv(self):
        """Импорт CSV файла"""
        if not self.db_manager.conn:
            messagebox.showwarning("Предупреждение", "Сначала подключитесь к базе данных")
            return
        
        csv_file = filedialog.askopenfilename(
            title="Выберите CSV файл",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if csv_file:
            table_name = os.path.splitext(os.path.basename(csv_file))[0]
            success, message = self.db_manager.import_csv(csv_file, table_name)
            
            if success:
                self.log_message(message)
                self.refresh_tables()
            else:
                messagebox.showerror("Ошибка", message)
    
    def export_csv(self):
        """Экспорт таблицы в CSV"""
        if not self.tables_listbox.curselection():
            messagebox.showwarning("Предупреждение", "Выберите таблицу для экспорта")
            return
        
        table_name = self.tables_listbox.get(self.tables_listbox.curselection()[0])
        
        csv_file = filedialog.asksaveasfilename(
            title="Экспорт в CSV",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if csv_file:
            success, message = self.db_manager.export_csv(table_name, csv_file)
            
            if success:
                self.log_message(message)
            else:
                messagebox.showerror("Ошибка", message)
    
    def import_json(self):
        """Импорт JSON файла"""
        if not self.db_manager.conn:
            messagebox.showwarning("Предупреждение", "Сначала подключитесь к базе данных")
            return
        
        json_file = filedialog.askopenfilename(
            title="Выберите JSON файл",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if json_file:
            table_name = os.path.splitext(os.path.basename(json_file))[0]
            success, message = self.db_manager.import_json(json_file, table_name)
            
            if success:
                self.log_message(message)
                self.refresh_tables()
            else:
                messagebox.showerror("Ошибка", message)
    
    def export_json(self):
        """Экспорт таблицы в JSON"""
        if not self.tables_listbox.curselection():
            messagebox.showwarning("Предупреждение", "Выберите таблицу для экспорта")
            return
        
        table_name = self.tables_listbox.get(self.tables_listbox.curselection()[0])
        
        json_file = filedialog.asksaveasfilename(
            title="Экспорт в JSON",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if json_file:
            success, message = self.db_manager.export_json(table_name, json_file)
            
            if success:
                self.log_message(message)
            else:
                messagebox.showerror("Ошибка", message)


def main():
    root = tk.Tk()
    app = DatabaseGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()