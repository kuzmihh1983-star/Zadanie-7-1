import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import  requests
from io import BytesIO
import random


class CatApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Котики!")
        self.root.geometry("700x600")
        self.root.configure(bg='#f0f8ff')
        self.root.minsize(500, 400)  # Минимальный размер окна

        # Список доступных тегов
        self.ALLOWED_TAGS = [
            'cute', 'sleep', 'jump', 'smile', 'fight',
            'black', 'white', 'red', 'siamese', 'bengal'
        ]

        # URL для получения случайного котика
        self.base_url = 'https://cataas.com/cat'

        self.setup_ui()

    def setup_ui(self):
        # Создаем стиль для элементов интерфейса
        style = ttk.Style()
        style.configure('TFrame', background='#f0f8ff')
        style.configure('TLabel', background='#f0f8ff', font=('Arial', 12))
        style.configure('Title.TLabel', background='#f0f8ff', font=('Arial', 16, 'bold'))
        style.configure('TButton', font=('Arial', 12))
        style.configure('TCombobox', font=('Arial', 12))

        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        title_label = ttk.Label(main_frame, text="Генератор котиков", style='Title.TLabel')
        title_label.pack(pady=10)

        # Фрейм для элементов управления
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=10)

        # Метка и выпадающий список для тегов
        tag_label = ttk.Label(control_frame, text="Выберите тег:")
        tag_label.grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)

        self.tag_combobox = ttk.Combobox(control_frame, values=self.ALLOWED_TAGS, state="readonly")
        self.tag_combobox.grid(row=0, column=1, padx=5, pady=5, sticky=tk.EW)
        self.tag_combobox.set('cute')  # значение по умолчанию

        # Кнопки
        button_frame = ttk.Frame(control_frame)
        button_frame.grid(row=1, column=0, columnspan=2, pady=10)

        load_button = ttk.Button(button_frame, text="Новый котик", command=self.load_new_cat)
        load_button.pack(side=tk.LEFT, padx=5)

        random_button = ttk.Button(button_frame, text="Случайный котик", command=self.load_random_cat)
        random_button.pack(side=tk.LEFT, padx=5)

        open_window_button = ttk.Button(button_frame, text="Открыть в новом окне", command=self.open_new_window)
        open_window_button.pack(side=tk.LEFT, padx=5)

        # Настройка весов для адаптивного интерфейса
        control_frame.columnconfigure(1, weight=1)

        # Изображение котика
        self.image_frame = ttk.Frame(main_frame, relief=tk.SUNKEN, borderwidth=2)
        self.image_frame.pack(pady=10, fill=tk.BOTH, expand=True)

        self.cat_label = ttk.Label(self.image_frame, text="Загрузка котика...")
        self.cat_label.pack(expand=True)

        # Статус бар
        self.status_var = tk.StringVar()
        self.status_var.set("Готово к загрузке котиков!")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        # Загружаем первое изображение
        self.load_new_cat()

    def get_cat_url(self, use_tag=True):
        """Генерирует URL для запроса котика"""
        if use_tag:
            tag = self.tag_combobox.get()
            if tag and tag in self.ALLOWED_TAGS:
                return f'{self.base_url}/{tag}?{random.random()}'

        # Если тег не выбран или use_tag=False, возвращаем базовый URL
        return f'{self.base_url}?{random.random()}'

    def load_image(self, url):
        try:
            self.status_var.set("Загрузка изображения...")
            self.root.update()

            response = requests.get(url, timeout=10)
            response.raise_for_status()

            # Проверяем, что ответ действительно содержит изображение
            if 'image' not in response.headers.get('Content-Type', ''):
                messagebox.showerror("Ошибка", "Сервер вернул не изображение")
                return None

            image_data = BytesIO(response.content)
            img = Image.open(image_data)

            # Изменяем размер изображения, сохраняя пропорции
            max_width, max_height = 550, 450
            img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)

            # Создаем фон для изображения, если оно меньше максимального размера
            if img.width < max_width or img.height < max_height:
                background = Image.new('RGB', (max_width, max_height), (240, 248, 255))
                offset = ((max_width - img.width) // 2, (max_height - img.height) // 2)
                background.paste(img, offset)
                img = background

            return ImageTk.PhotoImage(img)

        except requests.exceptions.RequestException as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить изображение: {e}")
            return None
        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла непредвиденная ошибка: {e}")
            return None

    def load_new_cat(self):
        """Загружает нового котика с выбранным тегом"""
        url = self.get_cat_url(use_tag=True)
        img = self.load_image(url)

        if img:
            self.cat_label.configure(image=img)
            self.cat_label.image = img
            self.status_var.set("Котик успешно загружен!")
        else:
            self.cat_label.configure(text="Не удалось загрузить котика :(")
            self.status_var.set("Ошибка загрузки")

    def load_random_cat(self):
        """Загружает совершенно случайного котика без тега"""
        url = self.get_cat_url(use_tag=False)
        img = self.load_image(url)

        if img:
            self.cat_label.configure(image=img)
            self.cat_label.image = img
            self.status_var.set("Случайный котик успешно загружен!")
        else:
            self.cat_label.configure(text="Не удалось загрузить котика :(")
            self.status_var.set("Ошибка загрузки")

    def open_new_window(self):
        """Открывает изображение котика в новом окне"""
        # Всегда используем выбранный тег для нового окна
        url = self.get_cat_url(use_tag=True)
        img = self.load_image(url)

        if img:
            new_window = tk.Toplevel(self.root)
            new_window.title("Котик в отдельном окне")
            new_window.geometry("600x500")
            new_window.configure(bg='#f0f8ff')

            # Центрируем новое окно относительно главного
            new_window.transient(self.root)
            new_window.grab_set()

            x = self.root.winfo_x() + (self.root.winfo_width() - 600) // 2
            y = self.root.winfo_y() + (self.root.winfo_height() - 500) // 2
            new_window.geometry(f"+{x}+{y}")

            # Фрейм для изображения с прокруткой
            img_frame = ttk.Frame(new_window)
            img_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            # Холст для изображения с возможностью прокрутки
            canvas = tk.Canvas(img_frame, bg='#f0f8ff')
            scrollbar_y = ttk.Scrollbar(img_frame, orient=tk.VERTICAL, command=canvas.yview)
            scrollbar_x = ttk.Scrollbar(img_frame, orient=tk.HORIZONTAL, command=canvas.xview)

            canvas.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

            # Размещаем элементы
            canvas.grid(row=0, column=0, sticky=tk.NSEW)
            scrollbar_y.grid(row=0, column=1, sticky=tk.NS)
            scrollbar_x.grid(row=1, column=0, sticky=tk.EW)

            # Настраиваем веса для адаптивности
            img_frame.columnconfigure(0, weight=1)
            img_frame.rowconfigure(0, weight=1)

            # Добавляем изображение на холст
            canvas.image = img  # сохраняем ссылку
            canvas.create_image(0, 0, anchor=tk.NW, image=img)

            # Обновляем область прокрутки
            canvas.update_idletasks()
            canvas.config(scrollregion=canvas.bbox(tk.ALL))

            close_button = ttk.Button(new_window, text="Закрыть", command=new_window.destroy)
            close_button.pack(pady=10)

            # Фокус на новом окне
            new_window.focus_set()


def main():
    root = tk.Tk()
    app = CatApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
