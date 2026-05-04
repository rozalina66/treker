import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import json
import os

# --- Конфигурация ---
DATA_FILE = "data.json"
DATE_FORMAT = "%Y-%m-%d" # Формат даты для JSON и фильтрации

class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Дневник погоды")
        self.root.geometry("800x500")
        
        # Список для хранения данных в памяти
        self.weather_data = []
        
        # Создание виджетов
        self.create_widgets()
        
        # Загрузка данных из файла при запуске
        self.load_data()
        
    def create_widgets(self):
        # --- Рамка для ввода данных ---
        input_frame = ttk.LabelFrame(self.root, text="Новая запись", padding=(10, 5))
        input_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        # Дата
        ttk.Label(input_frame, text="Дата:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.date_entry = DateEntry(input_frame, date_pattern='yyyy-mm-dd')
        self.date_entry.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        # Температура
        ttk.Label(input_frame, text="Температура (°C):").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.temp_entry = ttk.Entry(input_frame)
        self.temp_entry.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        # Описание
        ttk.Label(input_frame, text="Описание:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.desc_entry = ttk.Entry(input_frame)
        self.desc_entry.grid(row=2, column=1, padx=5, pady=5, columnspan=2, sticky="ew")

        # Осадки (Да/Нет)
        ttk.Label(input_frame, text="Осадки:").grid(row=3, column=0, padx=5, pady=5, sticky="w")
        self.rain_var = tk.BooleanVar()
        ttk.Checkbutton(input_frame, text="Да", variable=self.rain_var).grid(row=3, column=1, padx=5, pady=5, sticky="w")

        # Кнопка добавления
        ttk.Button(input_frame, text="Добавить запись", command=self.add_record).grid(row=4, column=0, columnspan=3, pady=10)


        # --- Таблица для отображения записей ---
        self.tree = ttk.Treeview(self.root, columns=("date", "temp", "desc", "rain"), show='headings')
        self.tree.heading("date", text="Дата")
        self.tree.heading("temp", text="Температура")
        self.tree.heading("desc", text="Описание")
        self.tree.heading("rain", text="Осадки")
        
        self.tree.column("date", width=120)
        self.tree.column("temp", width=100)
        self.tree.column("desc", width=300)
        self.tree.column("rain", width=80)
        
        self.tree.grid(row=1, column=0, columnspan=2, padx=10, pady=(0, 10), sticky="nsew")

        # --- Рамка для фильтрации ---
        filter_frame = ttk.LabelFrame(self.root, text="Фильтр", padding=(10, 5))
        filter_frame.grid(row=2, column=0, padx=10, pady=10)

        # Фильтр по дате
        ttk.Label(filter_frame, text="Дата:").grid(row=0, column=0, padx=5, pady=5)
        self.filter_date_entry = ttk.Entry(filter_frame)
        self.filter_date_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Button(filter_frame, text="Фильтровать по дате", command=self.filter_by_date).grid(row=0, column=2, padx=5)

         # Фильтр по температуре
        ttk.Label(filter_frame, text="Температура >").grid(row=1, column=0, padx=5, pady=(10, 5))
        self.filter_temp_entry = ttk.Entry(filter_frame)
        self.filter_temp_entry.grid(row=1, column=1, padx=5, pady=(10, 5))
        
        ttk.Button(filter_frame, text="Фильтровать по температуре", command=self.filter_by_temp).grid(row=1, column=2, padx=(5, 40), pady=(10 ,5))


         # --- Кнопки управления ---
         # Сохранить / Загрузить
         # Используем Frame для выравнивания кнопок справа
         btn_frame = ttk.Frame(self.root)
         btn_frame.grid(row=2, column=1)
         
         ttk.Button(btn_frame, text="Сохранить в файл", command=self.save_data).pack(pady=(10 ,5))
         ttk.Button(btn_frame, text="Загрузить из файла", command=self.load_data).pack(pady=(5 ,10))
         
         # Настройка весов для растягивания таблицы
         self.root.grid_rowconfigure(1, weight=1)
         self.root.grid_columnconfigure(0, weight=1)

    def add_record(self):
        """Метод для добавления новой записи после валидации."""
        
        date = self.date_entry.get_date().strftime(DATE_FORMAT)
        
         # Валидация температуры
         try:
             temp = float(self.temp_entry.get())
             if temp < -100 or temp > 100: # Проверка на здравый смысл
                 raise ValueError("Температура вне диапазона (-100..100)")
         except ValueError:
             messagebox.showerror("Ошибка", "Температура должна быть числом!")
             return

         desc = self.desc_entry.get().strip()
         if not desc:
             messagebox.showerror("Ошибка", "Описание не может быть пустым!")
             return

         rain = "Да" if self.rain_var.get() else "Нет"
         
         # Добавление в таблицу и в список данных
         self.tree.insert("", "end", values=(date, f"{temp}°C", desc[:47] + ("..." if len(desc) > 47 else ""), rain))
         
         record = {
             "date": date,
             "temperature": temp,
             "description": desc,
             "rain": self.rain_var.get()
         }
         self.weather_data.append(record)
         
         # Очистка полей после добавления
         self.temp_entry.delete(0, 'end')
         self.desc_entry.delete(0,'end')
         self.rain_var.set(False)

    def filter_by_date(self):
        """Фильтрация записей по дате."""
        
        filter_date = self.filter_date_entry.get().strip()
        
         if not filter_date:
             messagebox.showwarning("Предупреждение", "Введите дату для фильтрации!")
             return

         for child in self.tree.get_children():
             self.tree.delete(child)
             
         for record in self.weather_data:
             if record["date"] == filter_date:
                 self.tree.insert("", "end", values=(record["date"], 
                                                    f"{record['temperature']}°C", 
                                                    record["description"][:47] + ("..." if len(record["description"]) > 47 else ""), 
                                                    "Да" if record["rain"] else "Нет"))

    def filter_by_temp(self):
         """Фильтрация записей по температуре (выше заданной)."""
         
          try:
              temp_threshold = float(self.filter_temp_entry.get())
          except ValueError:
              messagebox.showerror("Ошибка", "Порог температуры должен быть числом!")
              return

          for child in self.tree.get_children():
              self.tree.delete(child)
              
          for record in self.weather_data:
              if record["temperature"] > temp_threshold:
                  self.tree.insert("", "end", values=(record["date"], 
                                                     f"{record['temperature']}°C", 
                                                     record["description"][:47] + ("..." if len(record["description"]) > 47 else ""), 
                                                     "Да" if record["rain"] else "Нет"))

    def save_data(self):
         """Сохранение данных из памяти в файл JSON."""
         
          with open(DATA_FILE, 'w', encoding='utf-8') as f:
              json.dump(self.weather_data, f, ensure_ascii=False , indent=4)
          messagebox.showinfo("Успех", f"Данные сохранены в {DATA_FILE}")

    def load_data(self):
         """Загрузка данных из файла JSON в память и отображение в таблице."""
         
          # Очистка текущей таблицы и списка данных перед загрузкой
          for child in self.tree.get_children():
              self.tree.delete(child)
          self.weather_data.clear()
          
          if not os.path.exists(DATA_FILE):
              messagebox.showinfo("Информация", f"Файл {DATA_FILE} не найден. Будет создан при сохранении.")
              return

          try:
              with open(DATA_FILE , 'r', encoding='utf-8') as f:
                  data = json.load(f)
                  
                  for record in data:
                      self.weather_data.append(record)
                      self.tree.insert("", "end", values=(record["date"], 
                             