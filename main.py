import task_generator, task_solver
import os,re
import customtkinter as ctk
from tkinter import filedialog

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
project_root = os.path.dirname(os.path.abspath(__file__))
print(project_root)

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.folder_entry = None
        self.title("Задача о рюкзаке")
        self.geometry("500x400")

        # Основной контейнер
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        self.minsize(800, 600)

        # Показываем главное меню
        self.show_main_menu()

    def clear_frame(self):
        """Очищает все виджеты внутри main_frame"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def show_main_menu(self):
        """Главное меню с двумя кнопками"""
        self.clear_frame()

        label = ctk.CTkLabel(
            self.main_frame,
            text="Выберите действие",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        label.pack(pady=50)

        # Кнопка "Генерация задачи"
        gen_btn = ctk.CTkButton(
            self.main_frame,
            text="Генерация задачи",
            height=50,
            font=ctk.CTkFont(size=16),
            command=self.show_generation_screen
        )
        gen_btn.pack(pady=10, padx=50, fill="x")

        # Кнопка "Решение задачи"
        solve_btn = ctk.CTkButton(
            self.main_frame,
            text="Решение задачи",
            height=50,
            font=ctk.CTkFont(size=16),
            command=self.show_solution_screen
        )
        solve_btn.pack(pady=10, padx=50, fill="x")

    def show_generation_screen(self):
        """Экран генерации (пустой)"""
        self.clear_frame()

        # Кнопка назад
        back_btn = ctk.CTkButton(
            self.main_frame,
            text="← Назад",
            width=80,
            command=self.show_main_menu
        )
        back_btn.pack(anchor="nw", pady=10, padx=10)

        # Кнопка генерации задачи (функция в конце)
        generate_btn = ctk.CTkButton(
            self.main_frame,
            text="Сгенерировать задачу",
            width=150
        )
        generate_btn.pack(pady=20)

        # Скроллируемый фрейм
        scrollable_frame = ctk.CTkScrollableFrame(self.main_frame, fg_color="transparent")
        scrollable_frame.pack(padx=20, fill="both", expand=True)

        # Контейнер для полей ввода (сетка 2 колонки)
        fields_frame = ctk.CTkFrame(scrollable_frame, fg_color="transparent")
        fields_frame.pack(fill="both", expand=True)

        # Настройка сетки
        fields_frame.grid_columnconfigure(0, weight=1, pad=10)
        fields_frame.grid_columnconfigure(1, weight=1, pad=10)

        # Ряд 0: Папка и файл
        folder_label = ctk.CTkLabel(fields_frame, text="Папка сохранения:", anchor="w")
        folder_label.grid(row=0, column=0, pady=(0, 3), sticky="w")
        folder_frame = ctk.CTkFrame(fields_frame, fg_color="transparent")
        folder_frame.grid(row=1, column=0, pady=(0, 10), sticky="ew")
        folder_frame.grid_columnconfigure(0, weight=1)

        folder_entry = ctk.CTkEntry(folder_frame, placeholder_text=project_root)
        folder_entry.pack(side="left", fill="x", expand=True)
        folder_entry.configure(state="readonly")  # Делаем поле только для чтения self для чтения в

        def select_folder():
            """Открывает диалог выбора папки"""
            folder_path = filedialog.askdirectory(title="Выберите папку для сохранения", initialdir=project_root)
            if folder_path:
                folder_entry.configure(state="normal")  # Временно делаем доступным
                folder_entry.delete(0, "end")
                folder_entry.insert(0, folder_path)
                folder_entry.configure(state="readonly")  # Снова блокируем

        folder_btn = ctk.CTkButton(
            folder_frame,
            text="Обзор",
            width=60,
            command=select_folder
        )
        folder_btn.pack(side="right", padx=(10, 0))

        filename_label = ctk.CTkLabel(fields_frame, text="Название файла:", anchor="w")
        filename_label.grid(row=0, column=1, pady=(0, 3), sticky="w")

        filename_frame = ctk.CTkFrame(fields_frame, fg_color="transparent")
        filename_frame.grid(row=1, column=1, pady=(0, 10), sticky="ew")
        filename_frame.grid_columnconfigure(0, weight=1)

        filename_entry = ctk.CTkEntry(filename_frame, placeholder_text="задача")
        filename_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        # Кнопка переключения формата
        format_var = ctk.StringVar(value=".txt")
        format_btn = ctk.CTkButton(
            filename_frame,
            text=".txt",
            width=50,
            command=lambda: toggle_format()
        )
        format_btn.pack(side="right")

        def toggle_format(event=None):
            if format_var.get() == ".txt":
                format_var.set(".csv")
                format_btn.configure(text=".csv")
            else:
                format_var.set(".txt")
                format_btn.configure(text=".txt")

        def validate_filename(event=None):
            text = filename_entry.get()
            # Удаляем недопустимые символы
            cleaned = re.sub(r'[^a-zA-Zа-яА-Я0-9 _-]', '', text)
            if cleaned != text:
                filename_entry.delete(0, "end")
                filename_entry.insert(0, cleaned)

        filename_entry.bind("<KeyRelease>", validate_filename)



        # Ряд 1: n и capacity_ratio
        def validate_positive(char):
            if char == "":
                return True
            return char.isdigit() and int(char) >= 1
        n_label = ctk.CTkLabel(fields_frame, text="Кол-во предметов:", anchor="w")
        n_label.grid(row=2, column=0, pady=(0, 3), sticky="w")
        n_entry = ctk.CTkEntry(fields_frame, placeholder_text="10")
        n_entry.grid(row=3, column=0, pady=(0, 10), sticky="ew")
        n_entry.configure(
            validate="key",
            validatecommand=(n_entry.register(validate_positive), "%P")
        )

        capacity_label = ctk.CTkLabel(fields_frame, text="Коэффициент заполнения: 0.50", anchor="w")
        capacity_label.grid(row=2, column=1, pady=(0, 3), sticky="w")
        capacity_slider = ctk.CTkSlider(fields_frame, from_=0.01, to=1.0, number_of_steps=100,
                                        command=lambda v: capacity_label.configure(
                                            text=f"Коэффициент заполнения: {v:.2f}"))
        capacity_slider.grid(row=3, column=1, pady=(0, 10), sticky="ew")
        capacity_slider.set(0.5)

        # Ряд 2: min_weight и max_weight
        min_weight_label = ctk.CTkLabel(fields_frame, text="Минимальный вес:", anchor="w")
        min_weight_label.grid(row=4, column=0, pady=(0, 3), sticky="w")
        min_weight_entry = ctk.CTkEntry(fields_frame, placeholder_text="1")
        min_weight_entry.grid(row=5, column=0, pady=(0, 10), sticky="ew")

        max_weight_label = ctk.CTkLabel(fields_frame, text="Максимальный вес:", anchor="w")
        max_weight_label.grid(row=4, column=1, pady=(0, 3), sticky="w")
        max_weight_entry = ctk.CTkEntry(fields_frame, placeholder_text="10")
        max_weight_entry.grid(row=5, column=1, pady=(0, 10), sticky="ew")

        min_weight_entry.configure(
            validate="key",
            validatecommand=(min_weight_entry.register(validate_positive), "%P")
        )

        max_weight_entry.configure(
            validate="key",
            validatecommand=(max_weight_entry.register(validate_positive), "%P")
        )

        # Ряд 3: min_value и max_value
        min_value_label = ctk.CTkLabel(fields_frame, text="Минимальная цена:", anchor="w")
        min_value_label.grid(row=6, column=0, pady=(0, 3), sticky="w")
        min_value_entry = ctk.CTkEntry(fields_frame, placeholder_text="1")
        min_value_entry.grid(row=7, column=0, pady=(0, 10), sticky="ew")

        max_value_label = ctk.CTkLabel(fields_frame, text="Максимальная цена:", anchor="w")
        max_value_label.grid(row=6, column=1, pady=(0, 3), sticky="w")
        max_value_entry = ctk.CTkEntry(fields_frame, placeholder_text="100")
        max_value_entry.grid(row=7, column=1, pady=(0, 10), sticky="ew")

        min_value_entry.configure(
            validate="key",
            validatecommand=(min_value_entry.register(validate_positive), "%P")
        )

        max_value_entry.configure(
            validate="key",
            validatecommand=(max_value_entry.register(validate_positive), "%P")
        )

        # Функции для проверки min < max
        def check_min_weight(event=None):
            min_val = int(min_weight_entry.get()) if min_weight_entry.get() else 1
            max_val = int(max_weight_entry.get()) if max_weight_entry.get() else 10
            if min_val >= max_val:
                min_weight_entry.configure(border_color="red")
                max_weight_entry.configure(border_color="red")
            else:
                min_weight_entry.configure(border_color="")
                max_weight_entry.configure(border_color="")

        def check_max_weight(event=None):
            min_val = int(min_weight_entry.get()) if min_weight_entry.get() else 1
            max_val = int(max_weight_entry.get()) if max_weight_entry.get() else 10
            if max_val <= min_val:
                max_weight_entry.configure(border_color="red")
                min_weight_entry.configure(border_color="red")
            else:
                max_weight_entry.configure(border_color="")
                min_weight_entry.configure(border_color="")

        def check_min_value(event=None):
            min_val = int(min_value_entry.get()) if min_value_entry.get() else 1
            max_val = int(max_value_entry.get()) if max_value_entry.get() else 100
            if min_val >= max_val:
                min_value_entry.configure(border_color="red")
                max_value_entry.configure(border_color="red")
            else:
                min_value_entry.configure(border_color="")
                max_value_entry.configure(border_color="")

        def check_max_value(event=None):
            min_val = int(min_value_entry.get()) if min_value_entry.get() else 1
            max_val = int(max_value_entry.get()) if max_value_entry.get() else 100
            if max_val <= min_val:
                max_value_entry.configure(border_color="red")
                min_value_entry.configure(border_color="red")
            else:
                max_value_entry.configure(border_color="")
                min_value_entry.configure(border_color="")

        # Привязываем проверки
        min_weight_entry.bind("<KeyRelease>", check_min_weight)
        max_weight_entry.bind("<KeyRelease>", check_max_weight)
        min_value_entry.bind("<KeyRelease>", check_min_value)
        max_value_entry.bind("<KeyRelease>", check_max_value)


        # Ряд 4: seed и correlation
        seed_label = ctk.CTkLabel(fields_frame, text="Сид:", anchor="w")
        seed_label.grid(row=8, column=0, pady=(0, 3), sticky="w")
        seed_entry = ctk.CTkEntry(fields_frame, placeholder_text="42")
        seed_entry.grid(row=9, column=0, pady=(0, 10), sticky="ew")

        def validate_seed(char):
            if char == "":
                return True
            return char.isdigit()

        seed_entry.configure(
            validate="key",
            validatecommand=(seed_entry.register(validate_seed), "%P")
        )

        correlation_label = ctk.CTkLabel(fields_frame, text="Корреляция (от -1 до 1):", anchor="w")
        correlation_label.grid(row=8, column=1, pady=(0, 3), sticky="w")
        correlation_entry = ctk.CTkEntry(fields_frame, placeholder_text="0.0")
        correlation_entry.grid(row=9, column=1, pady=(0, 10), sticky="ew")

        def fix_correlation(event=None):
            text = correlation_entry.get()
            text = text.replace(",", ".")
            correlation_entry.delete(0, "end")
            correlation_entry.insert(0, text)

            if text and text not in ["-", ".", "-."]:
                try:
                    val = float(text)
                    if val < -1 or val > 1:
                        correlation_entry.configure(border_color="red")
                    else:
                        correlation_entry.configure(border_color="")
                except ValueError:
                    correlation_entry.configure(border_color="red")

        correlation_entry.bind("<KeyRelease>", fix_correlation)

        fields = {
            'folder': folder_entry,
            'filename': filename_entry,
            'format': format_var,
            'n': n_entry,
            'capacity': capacity_slider,
            'min_weight': min_weight_entry,
            'max_weight': max_weight_entry,
            'min_value': min_value_entry,
            'max_value': max_value_entry,
            'seed': seed_entry,
            'correlation': correlation_entry
        }

        # Привязываем команду к кнопке генерации
        generate_btn.configure(command=lambda: self.generate_task(fields))

    def generate_task(self, fields):
        """Генерация задачи с проверкой данных"""
        # Проверяем поля с красной обводкой
        has_errors = False

        for key in ['min_weight', 'max_weight', 'min_value', 'max_value', 'correlation']:
            if fields[key].cget("border_color") == "red":
                has_errors = True
                break

        if has_errors:
            # Показываем попап
            popup = ctk.CTkToplevel(self)
            popup.title("Ошибка")
            popup.geometry("300x150")
            popup.transient(self)
            popup.grab_set()

            popup.update_idletasks()
            x = (popup.winfo_screenwidth() - 300) // 2
            y = (popup.winfo_screenheight() - 150) // 2
            popup.geometry(f"+{x}+{y}")

            label = ctk.CTkLabel(
                popup,
                text="Некорректные данные!\nПроверьте поля с красной обводкой.",
                font=ctk.CTkFont(size=14)
            )
            label.pack(padx=20, pady=20, fill="both", expand=True)

            ok_btn = ctk.CTkButton(
                popup,
                text="OK",
                width=80,
                command=popup.destroy
            )
            ok_btn.pack(pady=10)
        else:
            n = int(fields['n'].get()) if fields['n'].get() else 10
            min_w = int(fields['min_weight'].get()) if fields['min_weight'].get() else 1
            max_w = int(fields['max_weight'].get()) if fields['max_weight'].get() else 10
            min_v = int(fields['min_value'].get()) if fields['min_value'].get() else 1
            max_v = int(fields['max_value'].get()) if fields['max_value'].get() else 100
            seed = int(fields['seed'].get()) if fields['seed'].get() else 42
            corr = float(fields['correlation'].get().replace(',', '.')) if fields['correlation'].get() else 0.0
            capacity = fields['capacity'].get()

            file = os.path.join(
                fields['folder'].get() or project_root,
                (fields['filename'].get() or 'задача') + fields['format'].get()
            )

            generator = task_generator.TaskGenerator(n, min_w, max_w, min_v, max_v, capacity, corr, seed)
            generator.save_task(file)

    def show_solution_screen(self):
        """Экран решения со скроллируемым фреймом"""
        self.clear_frame()
        file_loaded: bool = False
        solver = task_solver.TaskSolver()
        solve = {
            'status' : False,
            'type' : 'Динамический 0/1',
            'resource' : {}
        }

        # Кнопка назад
        back_btn = ctk.CTkButton(
            self.main_frame,
            text="← Назад",
            width=80,
            command=self.show_main_menu
        )
        back_btn.pack(anchor="nw", pady=10, padx=10)

        # Создаем скроллируемый фрейм
        scrollable_frame = ctk.CTkScrollableFrame(self.main_frame)
        scrollable_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Верхний фрейм для загрузки файла
        top_frame = ctk.CTkFrame(
            scrollable_frame,
            height=100
        )
        top_frame.pack(fill="x", padx=5, pady=5)

        # Контейнер для строки с полем ввода и кнопками
        file_row = ctk.CTkFrame(top_frame, fg_color="transparent")
        file_row.pack(fill="x", padx=5, pady=5)

        # Левая часть: надпись + поле ввода
        left_part = ctk.CTkFrame(file_row, fg_color="transparent")
        left_part.pack(side="left", fill="x", expand=True)

        # Надпись "Путь к файлу"
        file_label = ctk.CTkLabel(left_part, text="Путь к файлу:", anchor="w")
        file_label.pack(anchor="w", pady=(0, 3))

        # Контейнер для поля ввода и кнопки "Обзор"
        entry_row = ctk.CTkFrame(left_part, fg_color="transparent")
        entry_row.pack(fill="x")

        file_entry = ctk.CTkEntry(entry_row, placeholder_text="Выберите файл...")
        file_entry.pack(side="left", fill="x", expand=True)
        file_entry.configure(state="readonly")

        def select_file():
            """Открывает диалог выбора файла"""

            file_path = filedialog.askopenfilename(title="Выберите файл",
                                                   filetypes=[
                                                       ("Все поддерживаемые", "*.csv *.txt"),
                                                       ("CSV файлы", "*.csv"),
                                                       ("Текстовые файлы", "*.txt")
                                                   ]
                                                   )
            if file_path:
                file_entry.configure(state="normal")
                file_entry.delete(0, "end")
                file_entry.insert(0, file_path)
                file_entry.configure(state="readonly")
                # Сбрасываем подсветку при выборе нового файла
                nonlocal file_loaded
                file_loaded = False
                solve['status'] = False
                file_entry.configure(
                    border_color="#E0E0E0",  # Стандартный серый цвет обводки
                    border_width=1
                )
                for widget in left_frame.winfo_children():
                    widget.destroy()
                for widget in right_frame.winfo_children():
                    widget.destroy()

        file_btn_browse = ctk.CTkButton(
            entry_row,
            text="Обзор",
            width=60,
            command=select_file
        )
        file_btn_browse.pack(side="right", padx=(10, 0))

        # Правая часть: фантомная надпись + кнопка "Загрузить"
        right_part = ctk.CTkFrame(file_row, fg_color="transparent")
        right_part.pack(side="right", padx=(20, 0))

        # Фантомная надпись (пустая, чтобы сохранить отступ сверху)
        phantom_label = ctk.CTkLabel(right_part, text="", anchor="w")
        phantom_label.pack(anchor="w", pady=(0, 3))

        def load_file():
            """Загружает выбранный файл в солвер"""
            nonlocal solver, file_loaded
            file_path = file_entry.get().strip()
            if file_path:
                try:
                    solver.loadfile(file_path)
                    file_loaded = True
                    file_entry.configure(
                        border_color="#4CAF50",
                        border_width=2
                    )
                    update_left_display_data()
                except Exception as e:
                    file_loaded = False
                    file_entry.configure(
                        border_color="#FF4444",
                        border_width=2
                    )
                    print(f"Ошибка загрузки файла: {e}")

        file_btn_load = ctk.CTkButton(
            right_part,
            text="Загрузить",
            width=80,
            command=load_file
        )
        file_btn_load.pack()

        # Контейнер для кнопок
        buttons_row = ctk.CTkFrame(top_frame, fg_color="transparent")
        buttons_row.pack(pady=(5, 0))

        #Кнопка переключения режима задачи
        mode_var = ctk.StringVar(value="Динамический 0/1")
        def toggle_mode():
            """Переключает режим работы"""
            current = mode_var.get()
            mode_var.set("Динамический 0/1" if current == "Жадный дробный" else "Жадный дробный")

        mode_btn = ctk.CTkButton(
            buttons_row,
            textvariable=mode_var,
            width=120,
            command=toggle_mode
        )
        mode_btn.pack(side="left", padx=5)


        # Кнопка "Решить"
        def solve_task():
            """Запускает решение"""
            nonlocal file_loaded
            if not file_loaded:
                return
            print("Решение запущено...")

            current_mode = mode_var.get()
            solve['type'] = current_mode

            try:
                if current_mode == "Динамический 0/1":
                    result = solver.solve_dp()
                else:
                    result = solver.solve_fractional()

                if result:
                    solve['status'] = True
                    solve['resource'] = result
                else:
                    solve['status'] = False
                    solve['resource'] = {}

            except Exception as e:
                print(f"Ошибка: {e}")
                solve['status'] = False
                solve['resource'] = {}
            update_right_display_data()

        solve_btn = ctk.CTkButton(
            buttons_row,
            text="Решить",
            width=80,
            command=solve_task
        )
        solve_btn.pack(side="left", padx=5)

        # Кнопка "Выгрузить"
        upload_btn = ctk.CTkButton(
            buttons_row,
            text="Выгрузить",
            width=80,
            command=lambda: upload_file(file_entry.get().strip(), upload_btn)
        )
        upload_btn.pack(side="right", padx=5)

        # Нижний контейнер (для левой и правой части)
        bottom_container = ctk.CTkFrame(
            scrollable_frame,
            fg_color="transparent"
        )
        bottom_container.pack(fill="both", expand=True, padx=5, pady=5)

        bottom_container.grid_columnconfigure(0, weight=1)
        bottom_container.grid_columnconfigure(1, weight=1)
        left_frame = ctk.CTkFrame(bottom_container)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        right_frame = ctk.CTkFrame(bottom_container)
        right_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        def update_left_display_data():
            """Показывает данные о рюкзаке в левой панели"""
            try:
                data = solver.return_data()

                # Создаем текст с информацией
                text = "ЗАДАЧА О РЮКЗАКЕ\n\n"
                text += f"Количество предметов: {data['n']}\n"
                text += f"Вместимость рюкзака: {data['capacity']}\n\n"
                text += f"{'№':>4}  {'Вес':>8}  {'Стоимость':>10}\n"

                for i in range(data['n']):
                    text += f"{i:>4}  {data['weights'][i]:>8}  {data['values'][i]:>10}\n"

                # Очищаем левую панель
                for widget in left_frame.winfo_children():
                    widget.destroy()

                # Показываем текст
                label = ctk.CTkLabel(
                    left_frame,
                    text=text,
                    font=("Courier New", 12),
                    justify="left"
                )
                label.pack(fill="both", expand=True, padx=10, pady=10)

            except Exception as e:
                print(f"Ошибка: {e}")

        def update_right_display_data():
            """Показывает результаты решения задачи о рюкзаке в правой панели"""
            try:
                # Очищаем правую панель
                for widget in right_frame.winfo_children():
                    widget.destroy()

                # Проверяем статус решения
                if not solve['status']:
                    label = ctk.CTkLabel(
                        right_frame,
                        text="РЕШЕНИЕ НЕ НАЙДЕНО\n\nНажмите кнопку 'Решить'",
                        font=("Courier New", 12),
                        justify="center"
                    )
                    label.pack(fill="both", padx=10, pady=10, anchor="n")
                    return

                # Получаем данные из ресурса
                resource = solve['resource']
                method_type = solve['type']
                # Создаем текст с информацией
                text = f"РЕШЕНИЕ: {method_type.upper()}\n\n"

                # Количество взятых предметов
                items_count = len(resource['items'])
                text += f"Взято предметов: {items_count}\n"

                # Общий вес
                text += f"Общий вес: {resource['total_weight']:.2f} / {solver.return_data()['capacity']:.2f}\n"

                # Общая стоимость
                text += f"Общая стоимость: {resource['max_value']:.2f}\n"

                # Время выполнения
                text += f"Время выполнения: {resource['time']:.6f} сек.\n\n"

                # Заголовки таблицы в зависимости от метода
                if method_type == "Жадный дробный":
                    text += f"{'№':>4}  {'Вес':>8}  {'Стоимость':>10}  {'Доля':>8}\n"

                    # Выводим предметы для дробного метода
                    for item in resource['items']:
                        text += f"{item['index']:>4}  "
                        text += f"{item['weight']:>8.2f}  "
                        text += f"{item['value']:>10.2f}  "
                        text += f"{item['fraction']:>8.2f}\n"

                else:  # "Динамический 0/1"
                    text += f"{'№':>4}  {'Вес':>8}  {'Стоимость':>10}\n"

                    # Выводим предметы для динамического метода
                    for item in resource['items']:
                        text += f"{item['index']:>4}  "
                        text += f"{item['weight']:>8.2f}  "
                        text += f"{item['value']:>10.2f}\n"

                # Создаем лейбл с текстом (КАК В ЛЕВОЙ КОЛОНКЕ)
                label = ctk.CTkLabel(
                    right_frame,
                    text=text,
                    font=("Courier New", 12),
                    justify="left"
                )
                label.pack(fill="both", padx=10, pady=10, anchor="n")

            except Exception as e:
                print(f"Ошибка в update_right_display_data: {e}")
                # Показываем сообщение об ошибке
                for widget in right_frame.winfo_children():
                    widget.destroy()

                error_label = ctk.CTkLabel(
                    right_frame,
                    text=f"ОШИБКА\n\n{str(e)}",
                    font=("Courier New", 12),
                    justify="center"
                )
                label.pack(fill="both", padx=10, pady=10, anchor="n")

        def upload_file(file_name,button):
            try:
                # Проверяем, есть ли решение
                if not solve['status']:
                    button.configure(fg_color="#FF4444")  # Красный цвет при ошибке
                    # Возвращаем цвет через 2 секунды
                    button.after(2000, lambda: button.configure(
                        fg_color=("#3B8ED0" if ctk.get_appearance_mode() == "Light" else "#1F6AA5")))
                    return False

                # Получаем данные решения
                resource = solve['resource']
                method_type = solve['type']

                # Разделяем путь и имя файла
                import os
                dir_path = os.path.dirname(file_name)  # Получаем путь к папке
                file_name_only = os.path.basename(file_name)  # Получаем только имя файла

                # Определяем расширение файла
                if '.' in file_name_only:
                    base_name, extension = file_name_only.rsplit('.', 1)
                    extension = '.' + extension
                else:
                    base_name = file_name_only
                    extension = '.txt'  # по умолчанию .txt

                # Формируем новое имя файла (с полным путем)
                if method_type == "Динамический 0/1":
                    new_file_name = os.path.join(dir_path, f"Решение динамический 0_1 {base_name}{extension}")
                else:  # "Жадный дробный"
                    new_file_name = os.path.join(dir_path, f"Решение жадный дробный {base_name}{extension}")

                # Открываем файл для записи
                with open(new_file_name, 'w', encoding='utf-8') as f:
                    # Первая строка: количество предметов, общий вес, общая стоимость
                    items_count = len(resource['items'])
                    total_weight = resource['total_weight']
                    max_value = resource['max_value']
                    f.write(f"{items_count} {total_weight:.2f} {max_value:.2f}\n")

                    # Вторая строка и далее: данные по предметам
                    if method_type == "Жадный дробный":
                        # Для дробного метода: индекс вес стоимость доля
                        for item in resource['items']:
                            f.write(
                                f"{item['index']} {item['weight']:.2f} {item['value']:.2f} {item['fraction']:.2f}\n")
                    else:  # "Динамический 0/1"
                        # Для динамического метода: индекс вес стоимость
                        for item in resource['items']:
                            f.write(f"{item['index']} {item['weight']:.2f} {item['value']:.2f}\n")

                button.configure(fg_color="#4CAF50")  # Зеленый цвет
                # Возвращаем стандартный цвет через 3 секунды
                button.after(3000, lambda: button.configure(
                    fg_color=("#3B8ED0" if ctk.get_appearance_mode() == "Light" else "#1F6AA5")))
                return True
                return True

            except Exception as e:
                button.configure(fg_color="#FF4444")
                # Возвращаем стандартный цвет через 2 секунды
                button.after(2000, lambda: button.configure(
                    fg_color=("#3B8ED0" if ctk.get_appearance_mode() == "Light" else "#1F6AA5")))
                return False

if __name__ == "__main__":
    app = App()
    app.mainloop()