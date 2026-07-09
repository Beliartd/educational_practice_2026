import random, csv,os
from typing import Optional, Dict, Any


class TaskGenerator:
    def __init__(
            self,
            n: int = 10,
            min_weight: int = 1,
            max_weight: int = 50,
            min_value: int = 1,
            max_value: int = 100,
            capacity_ratio: float = 0.5,
            correlation: float = 0.0,
            seed: Optional[int] = None
    ):
        """
        Args:
            n: Количество предметов
            min_weight: Минимальный вес предмета
            max_weight: Максимальный вес предмета
            min_value: Минимальная стоимость предмета
            max_value: Максимальная стоимость предмета
            capacity_ratio: Коэффициент заполнения рюкзака
            correlation: Корреляция между весом и ценой (-1 до 1)
            seed: Сид для воспроизводимости
        """
        self.n = n
        self.min_weight = min_weight
        self.max_weight = max_weight
        self.min_value = min_value
        self.max_value = max_value
        self.capacity_ratio = capacity_ratio
        self.correlation = correlation

        if seed is not None:
            random.seed(seed)
        self.seed = seed

    def generate(self) -> Dict[str, Any]:
        """
        Returns:
            {
                'weights': List[int],
                'values': List[int],
                'capacity': int,
                'n': int,
            }
        """
        # Генерируем веса
        weights = [random.randint(self.min_weight, self.max_weight)
                   for _ in range(self.n)]

        # Генерируем стоимости с учётом корреляции
        n = len(weights)
        values = []

        # Нормализуем веса к диапазону [0, 1]
        if self.max_weight == self.min_weight:
            normalized_weights = [0.5] * n
        else:
            normalized_weights = [(w - self.min_weight) / (self.max_weight - self.min_weight)
                                  for w in weights]

        for i, w_norm in enumerate(normalized_weights):
            # Базовая стоимость зависит от корреляции
            if self.correlation >= 0:
                # Положительная корреляция: чем тяжелее, тем дороже
                base_value = self.min_value + (self.max_value - self.min_value) * w_norm
            else:
                # Отрицательная корреляция: чем легче, тем дороже
                base_value = self.min_value + (self.max_value - self.min_value) * (1 - w_norm)

            # Добавляем шум, чтобы корреляция не была идеальной
            noise_strength = 1.0 - abs(self.correlation)

            # Шум в процентах от базовой стоимости
            if noise_strength > 0:
                noise_percent = random.uniform(-noise_strength, noise_strength)
                noise = int(base_value * noise_percent * 0.3)
            else:
                noise = 0

            # Итоговая стоимость с шумом
            final_value = int(base_value + noise)

            # Гарантируем, что стоимость в допустимом диапазоне
            final_value = max(self.min_value, min(self.max_value, final_value))
            values.append(final_value)

        # Вычисляем ёмкость
        total_weight = sum(weights)
        capacity = int(total_weight * self.capacity_ratio)

        # Гарантируем, что хотя бы один предмет влезает
        max_item_weight = max(weights)
        if capacity < max_item_weight:
            capacity = max_item_weight

        # Гарантируем, что не все предметы влезают (задача не тривиальна)
        if capacity >= total_weight:
            capacity = int(total_weight * self.capacity_ratio)

        return {
            'weights': weights,
            'values': values,
            'capacity': capacity,
            'n': self.n
        }

    def save_task(self, filename: str) -> None:
        """
        Сохраняет задачу в файл.
        Формат определяется по расширению файла:
        - .txt: первая строка: n capacity, следующие строки: weight value
        - .csv: первая строка: n,capacity, следующие строки: weight,value
        """
        task = self.generate()

        # Получаем расширение файла (в нижнем регистре)
        _, ext = os.path.splitext(filename)
        ext = ext.lower()

        if ext == '.txt':
            with open(filename, 'w') as f:
                f.write(f"{task['n']} {task['capacity']}\n")
                for weight, value in zip(task['weights'], task['values']):
                    f.write(f"{weight} {value}\n")

        elif ext == '.csv':
            with open(filename, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([task['n'], task['capacity']])
                for weight, value in zip(task['weights'], task['values']):
                    writer.writerow([weight, value])

        else:
            raise ValueError(f"Неподдерживаемое расширение файла: {ext}. Используйте .txt или .csv")

    def __repr__(self) -> str:
        """Краткое представление генератора."""
        return (f"KnapsackTaskGenerator(n={self.n}, "
                f"weights=[{self.min_weight}-{self.max_weight}], "
                f"values=[{self.min_value}-{self.max_value}], "
                f"capacity_ratio={self.capacity_ratio}, "
                f"correlation={self.correlation}, "
                f"seed={self.seed})")