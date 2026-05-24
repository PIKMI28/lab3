# -*- coding: utf-8 -*-
# Лабораторная работа №3: ООП и GUI на Python
# МОЙ ВАРИАНТ 2: Классы Книга и Библиотека + GUI для поиска

import os
import re
import pickle
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
from abc import ABC, abstractmethod

# ========== ЗАДАНИЕ 1 ==========
# Дополнение класса Fraction
class Fraction(object):
    """Класс для работы с дробями с перегрузкой операторов"""
    
    def __init__(self, num, den):
        self._num = num
        self._den = den
        self.reduce()
    
    def __str__(self):
        return "%d/%d" % (self._num, self._den)
    
    def __neg__(self):
        """Унарный минус: возвращает дробь с противоположным знаком"""
        return Fraction(-self._num, self._den)
    
    def __invert__(self):
        """Побитовая инверсия (переворачивание дроби)"""
        return Fraction(self._den, self._num)
    
    def __pow__(self, power):
        """Возведение в степень"""
        return Fraction(self._num ** power, self._den ** power)
    
    def __float__(self):
        """Преобразование в вещественное число"""
        return self._num / self._den
    
    def __int__(self):
        """Преобразование в целое число (отбрасывание дробной части)"""
        return self._num // self._den
    
    def reduce(self):
        """Сокращение дроби"""
        g = Fraction.gcd(self._num, self._den)
        self._num //= g
        self._den //= g
    
    @staticmethod
    def gcd(n, m):
        """Наибольший общий делитель (алгоритм Евклида)"""
        if m == 0:
            return n
        else:
            return Fraction.gcd(m, n % m)


def test_task1():
    """Тестирование задания 1"""
    print("\n--- Задание 1: Класс Fraction ---")
    frac = Fraction(7, 2)
    print(f"Исходная дробь: {frac}")
    print(f"-frac: {-frac}")
    print(f"~frac: {~frac}")
    print(f"frac**2: {frac**2}")
    print(f"float(frac): {float(frac)}")
    print(f"int(frac): {int(frac)}")


# ========== ЗАДАНИЕ 2 ==========
# Интерфейс для тегирования
class Taggable(ABC):
    @abstractmethod
    def tag(self):
        pass


class Book(Taggable):
    """Класс Книга с полями: название, автор, код"""
    _next_code = 1  # Статический член для генерации кодов
    
    def __init__(self, author, title):
        if not title or title.strip() == "":
            raise ValueError("Название книги не может быть пустым!")
        
        self._author = author
        self._title = title
        self._code = None  # Код назначается при добавлении в библиотеку
    
    @property
    def code(self):
        return self._code
    
    def set_code(self, code):
        """Назначение кода книги (вызывается библиотекой)"""
        self._code = code
    
    def tag(self):
        """Создаёт теги из названия (слова, начинающиеся с большой буквы)"""
        words = self._title.split()
        # Возвращаем только слова, которые начинаются с большой буквы
        return [word for word in words if word and word[0].isupper()]
    
    def __str__(self):
        return f"[{self._code}] {self._author} '{self._title}'"


class Library:
    """Класс Библиотека с полями: адрес, номер"""
    
    def __init__(self, number, address):
        self._number = number
        self._address = address
        self._books = []  # Список книг в библиотеке
        self._next_code = 1  # Счётчик для кодов книг
    
    def __iadd__(self, book):
        """Оператор += для добавления книги в библиотеку"""
        if isinstance(book, Book):
            # Назначаем код книге
            book.set_code(self._next_code)
            self._next_code += 1
            self._books.append(book)
        return self
    
    def __iter__(self):
        """Итератор по книгам в библиотеке"""
        return iter(self._books)
    
    def __len__(self):
        return len(self._books)
    
    def __getitem__(self, index):
        return self._books[index]


def test_task2():
    """Тестирование задания 2"""
    print("\n--- Задание 2: Классы Книга и Библиотека ---")
    
    lib = Library(1, "51 Some str., NY")
    lib += Book("Leo Tolstoi", "War and Peace")
    lib += Book("Charles Dickens", "David Copperfield")
    
    print("Книги в библиотеке:")
    for book in lib:
        print(f"  {book}")
        print(f"    Теги: {book.tag()}")


# ========== ЗАДАНИЕ 3 ==========
# ГРАФИЧЕСКАЯ ОБОЛОЧКА ДЛЯ ПОИСКА СТРОК (ВАРИАНТ 2 - ПОИСК ВРЕМЕНИ)
class SearchApp:
    """Приложение для поиска времени в текстовых файлах"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Поиск времени в файлах")
        self.root.geometry("800x500")
        
        # Настройка лог-файла
        self.log_file = "script18.log"
        self.check_log_file()
        
        # Результаты поиска (список строк для отображения)
        self.results = []
        
        # Создание GUI
        self.create_menu()
        self.create_widgets()
        self.create_statusbar()
        
        # Текущий обработанный файл
        self.current_file = None
        self.current_file_size = 0
    
    def check_log_file(self):
        """Проверка наличия лог-файла"""
        if not os.path.exists(self.log_file):
            messagebox.showinfo(
                "Информация",
                "Файл лога не найден. Файл будет создан автоматически."
            )
            # Создаём пустой файл
            with open(self.log_file, 'w', encoding='utf-8') as f:
                pass
    
    def create_menu(self):
        """Создание строки меню"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Меню Файл
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Открыть...", command=self.open_file)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.root.quit)
        
        # Меню Лог
        log_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Лог", menu=log_menu)
        log_menu.add_command(label="Экспорт...", command=self.export_log)
        log_menu.add_command(label="Добавить в лог", command=self.append_to_log)
        log_menu.add_command(label="Просмотр", command=self.view_log)
    
    def create_widgets(self):
        """Создание виджетов"""
        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="5")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Список с результатами
        self.tree = ttk.Treeview(
            main_frame,
            columns=("file", "line", "pos", "time"),
            show="headings"
        )
        
        # Настройка колонок
        self.tree.heading("file", text="Файл")
        self.tree.heading("line", text="Строка")
        self.tree.heading("pos", text="Позиция")
        self.tree.heading("time", text="Найдено время")
        
        self.tree.column("file", width=300)
        self.tree.column("line", width=60)
        self.tree.column("pos", width=80)
        self.tree.column("time", width=120)
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Упаковка
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_statusbar(self):
        """Создание статусной строки"""
        self.statusbar = ttk.Frame(self.root)
        self.statusbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.status_label = ttk.Label(self.statusbar, text="Готов")
        self.status_label.pack(side=tk.LEFT, padx=5)
        
        self.size_label = ttk.Label(self.statusbar, text="")
        self.size_label.pack(side=tk.RIGHT, padx=5)
    
    def update_status(self, action, file_path=None, file_size=0):
        """Обновление статусной строки"""
        if file_path:
            self.status_label.config(text=f"Обработан файл {file_path}")
            # Форматирование размера с пробелами между разрядами
            size_str = f"{file_size:,}".replace(",", " ")
            self.size_label.config(text=f"{size_str} байт")
        elif action == "log":
            self.status_label.config(text="Открыт лог")
            self.size_label.config(text="")
        else:
            self.status_label.config(text="Готов")
            self.size_label.config(text="")
    
    def format_size(self, size):
        """Форматирование размера с пробелами"""
        return f"{size:,}".replace(",", " ")
    
    def search_in_file(self, file_path):
        """Поиск времени в файле (ВАРИАНТ 2)"""
        # Паттерн для времени: часы:минуты:секунды
        pattern = r'\b([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]\b'
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            file_size = os.path.getsize(file_path)
            found = []
            
            for line_num, line in enumerate(lines, 1):
                for match in re.finditer(pattern, line):
                    pos = match.start() + 1
                    found.append({
                        'file': os.path.basename(file_path),
                        'line': line_num,
                        'pos': pos,
                        'time': match.group()
                    })
            
            return found, file_size
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось прочитать файл: {e}")
            return [], 0
    
    def add_to_results(self, found_items):
        """Добавление результатов в список"""
        for item in found_items:
            self.results.append({
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'file': item['file'],
                'line': item['line'],
                'pos': item['pos'],
                'time': item['time']
            })
            
            # Добавляем в дерево
            self.tree.insert("", tk.END, values=(
                item['file'],
                item['line'],
                item['pos'],
                item['time']
            ))
    
    def clear_results(self):
        """Очистка результатов"""
        self.results = []
        for item in self.tree.get_children():
            self.tree.delete(item)
    
    def open_file(self):
        """Открытие файла для поиска"""
        file_path = filedialog.askopenfilename(
            title="Выберите файл для поиска",
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
        )
        
        if file_path:
            # Поиск в файле
            found_items, file_size = self.search_in_file(file_path)
            
            if found_items:
                # Добавляем результаты
                self.add_to_results(found_items)
                self.current_file = file_path
                self.current_file_size = file_size
                self.update_status(None, file_path, file_size)
                
                messagebox.showinfo(
                    "Поиск завершён",
                    f"Найдено {len(found_items)} вхождений времени в файле."
                )
            else:
                messagebox.showinfo(
                    "Поиск завершён",
                    "В файле не найдено ни одного вхождения времени."
                )
    
    def export_log(self):
        """Экспорт содержимого списка в файл"""
        if not self.results:
            messagebox.showwarning("Предупреждение", "Нет данных для экспорта!")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Сохранить результаты",
            defaultextension=".txt",
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("Дата/время\tФайл\tСтрока\tПозиция\tНайдено время\n")
                    for item in self.results:
                        f.write(f"{item['timestamp']}\t{item['file']}\t{item['line']}\t"
                               f"{item['pos']}\t{item['time']}\n")
                messagebox.showinfo("Экспорт", f"Данные сохранены в {file_path}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")
    
    def append_to_log(self):
        """Добавление содержимого списка в лог-файл"""
        if not self.results:
            messagebox.showwarning("Предупреждение", "Нет данных для добавления в лог!")
            return
        
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(f"\n--- Поиск выполнен: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---\n")
                f.write("Дата/время\tФайл\tСтрока\tПозиция\tНайдено время\n")
                for item in self.results:
                    f.write(f"{item['timestamp']}\t{item['file']}\t{item['line']}\t"
                           f"{item['pos']}\t{item['time']}\n")
            messagebox.showinfo("Лог", "Данные добавлены в лог-файл.")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось записать в лог: {e}")
    
    def view_log(self):
        """Просмотр лог-файла"""
        result = messagebox.askyesno(
            "Подтверждение",
            "Вы действительно хотите открыть лог? Данные последних поисков будут потеряны!"
        )
        
        if result:
            if not os.path.exists(self.log_file) or os.path.getsize(self.log_file) == 0:
                messagebox.showinfo("Лог", "Лог-файл пуст.")
                return
            
            try:
                # Очищаем текущие результаты
                self.clear_results()
                
                # Читаем лог-файл
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                
                # Парсим лог и заполняем результаты
                self.results = []
                for line in lines:
                    line = line.strip()
                    if line.startswith("---") or not line or line.startswith("Дата/время"):
                        continue
                    
                    parts = line.split('\t')
                    if len(parts) >= 5:
                        result_item = {
                            'timestamp': parts[0],
                            'file': parts[1],
                            'line': int(parts[2]),
                            'pos': int(parts[3]),
                            'time': parts[4]
                        }
                        self.results.append(result_item)
                        self.tree.insert("", tk.END, values=(
                            result_item['file'],
                            result_item['line'],
                            result_item['pos'],
                            result_item['time']
                        ))
                
                self.update_status("log")
                messagebox.showinfo("Лог", f"Загружено {len(self.results)} записей из лога.")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось прочитать лог: {e}")


def run_task3():
    """Запуск GUI приложения для задания 3"""
    root = tk.Tk()
    app = SearchApp(root)
    root.mainloop()


# ========== ЗАДАНИЕ 4 ==========
# Класс StringFormatter для форматирования строк
class StringFormatter:
    """Класс для форматирования строк с различными операциями"""
    
    def __init__(self, delimiter=' '):
        self.delimiter = delimiter
    
    def remove_short_words(self, text, n):
        """Удаление всех слов из строки, длина которых меньше n букв"""
        words = text.split(self.delimiter)
        filtered = [w for w in words if len(w) >= n]
        return self.delimiter.join(filtered)
    
    def replace_digits(self, text):
        """Замена всех цифр в строке на знак '*'"""
        return re.sub(r'\d', '*', text)
    
    def insert_spaces(self, text):
        """Вставка по одному пробелу между всеми символами в строке"""
        return ' '.join(text)
    
    def sort_by_length(self, text):
        """Сортировка слов по размеру"""
        words = text.split(self.delimiter)
        words.sort(key=len)
        return self.delimiter.join(words)
    
    def sort_lexicographically(self, text):
        """Сортировка слов в лексикографическом порядке"""
        words = text.split(self.delimiter)
        words.sort()
        return self.delimiter.join(words)


def test_task4():
    """Тестирование задания 4"""
    print("\n--- Задание 4: Класс StringFormatter ---")
    
    formatter = StringFormatter()
    test_text = "Hello123 world! This is a test string with 42 numbers."
    
    print(f"Исходная строка: {test_text}")
    print(f"Удаление слов короче 4: {formatter.remove_short_words(test_text, 4)}")
    print(f"Замена цифр на *: {formatter.replace_digits(test_text)}")
    print(f"Вставка пробелов: {formatter.insert_spaces(test_text)}")
    print(f"Сортировка по длине: {formatter.sort_by_length(test_text)}")
    print(f"Лексикографическая сортировка: {formatter.sort_lexicographically(test_text)}")


# ========== ЗАДАНИЕ 5 ==========
# GUI для демонстрации работы StringFormatter
class StringFormatterApp:
    """Графическое приложение для демонстрации StringFormatter"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("StringFormatter - Демонстрация")
        self.root.geometry("700x500")
        
        self.formatter = StringFormatter()
        
        self.create_widgets()
    
    def create_widgets(self):
        """Создание виджетов"""
        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Входная строка
        ttk.Label(main_frame, text="Входная строка:").pack(anchor=tk.W)
        self.input_text = tk.Text(main_frame, height=5, width=70)
        self.input_text.pack(fill=tk.X, pady=5)
        self.input_text.insert("1.0", "Пример строки с числами 123 и короткими словами")
        
        # Параметры
        params_frame = ttk.LabelFrame(main_frame, text="Параметры", padding="5")
        params_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(params_frame, text="Минимальная длина слова:").grid(row=0, column=0, sticky=tk.W)
        self.min_length = tk.IntVar(value=4)
        ttk.Spinbox(params_frame, from_=1, to=20, textvariable=self.min_length, width=5).grid(row=0, column=1, sticky=tk.W)
        
        # Чекбоксы для операций
        ttk.Label(params_frame, text="Операции форматирования:").grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        self.var_remove_short = tk.BooleanVar(value=False)
        self.var_replace_digits = tk.BooleanVar(value=False)
        self.var_insert_spaces = tk.BooleanVar(value=False)
        self.var_sort_by_length = tk.BooleanVar(value=False)
        self.var_sort_lex = tk.BooleanVar(value=False)
        
        ttk.Checkbutton(params_frame, text="Удалить короткие слова (< n)", 
                       variable=self.var_remove_short).grid(row=2, column=0, sticky=tk.W)
        ttk.Checkbutton(params_frame, text="Заменить цифры на *", 
                       variable=self.var_replace_digits).grid(row=3, column=0, sticky=tk.W)
        ttk.Checkbutton(params_frame, text="Вставить пробелы между символами", 
                       variable=self.var_insert_spaces).grid(row=4, column=0, sticky=tk.W)
        ttk.Checkbutton(params_frame, text="Сортировать слова по длине", 
                       variable=self.var_sort_by_length).grid(row=2, column=1, sticky=tk.W)
        ttk.Checkbutton(params_frame, text="Сортировать слова лексикографически", 
                       variable=self.var_sort_lex).grid(row=3, column=1, sticky=tk.W)
        
        # Кнопка форматирования
        ttk.Button(main_frame, text="Форматировать →", command=self.format_text).pack(pady=10)
        
        # Результат
        ttk.Label(main_frame, text="Результат:").pack(anchor=tk.W)
        self.output_text = tk.Text(main_frame, height=5, width=70)
        self.output_text.pack(fill=tk.X, pady=5)
    
    def format_text(self):
        """Применение выбранных операций форматирования"""
        text = self.input_text.get("1.0", tk.END).strip()
        
        if not text:
            self.output_text.delete("1.0", tk.END)
            self.output_text.insert("1.0", "Введите текст для форматирования")
            return
        
        # Применяем операции в логическом порядке
        result = text
        
        # 1. Удаление коротких слов
        if self.var_remove_short.get():
            result = self.formatter.remove_short_words(result, self.min_length.get())
        
        # 2. Замена цифр
        if self.var_replace_digits.get():
            result = self.formatter.replace_digits(result)
        
        # 3. Вставка пробелов (выполняется после сортировки)
        insert_spaces = self.var_insert_spaces.get()
        
        # 4. Сортировка по длине
        if self.var_sort_by_length.get():
            result = self.formatter.sort_by_length(result)
        
        # 5. Лексикографическая сортировка
        if self.var_sort_lex.get():
            result = self.formatter.sort_lexicographically(result)
        
        # Вставка пробелов (самая последняя операция)
        if insert_spaces:
            result = self.formatter.insert_spaces(result)
        
        # Вывод результата
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert("1.0", result)


def run_task5():
    """Запуск GUI для демонстрации StringFormatter"""
    root = tk.Tk()
    app = StringFormatterApp(root)
    root.mainloop()


# ========== ГЛАВНОЕ МЕНЮ ==========
def main():
    while True:
        print("\n" + "="*60)
        print("ЛАБОРАТОРНАЯ РАБОТА №3 (МОЙ ВАРИАНТ 2)")
        print("="*60)
        print("  1 - Класс Fraction (задание 1)")
        print("  2 - Классы Книга и Библиотека (задание 2)")
        print("  3 - GUI для поиска времени в файлах (задание 3)")
        print("  4 - Класс StringFormatter (задание 4)")
        print("  5 - GUI для StringFormatter (задание 5)")
        print("  0 - Выход")
        print("="*60)
        
        choice = input("Ваш выбор: ").strip()
        
        if choice == "0":
            print("До свидания!")
            break
        elif choice == "1":
            test_task1()
            input("Нажмите Enter для продолжения...")
        elif choice == "2":
            test_task2()
            input("Нажмите Enter для продолжения...")
        elif choice == "3":
            print("\nЗапуск GUI для поиска времени в файлах...")
            print("(Закройте окно приложения для возврата в меню)")
            run_task3()
        elif choice == "4":
            test_task4()
            input("Нажмите Enter для продолжения...")
        elif choice == "5":
            print("\nЗапуск GUI для демонстрации StringFormatter...")
            print("(Закройте окно приложения для возврата в меню)")
            run_task5()
        else:
            print("Неверный ввод!")


if __name__ == "__main__":
    main()
