import csv,os, time
from typing import Dict, Any


class TaskSolver:
    def __init__(self) -> None:
        self.n = 0
        self.capacity = 0
        self.weights = []
        self.values = []

    def loadfile(self, filename) -> None:
        """
                Args:
                    filename: название файла
                """
        # Получаем расширение файла (в нижнем регистре)
        _, ext = os.path.splitext(filename)
        ext = ext.lower()

        if ext == '.csv':
            with open(filename, 'r', newline='') as f:
                reader = csv.reader(f)
                rows = list(reader)

                if len(rows) == 0:
                    raise ValueError("Файл пуст")

                if len(rows[0]) < 2:
                    raise ValueError("Первая строка должна содержать количество и вместимость")

                self.n = int(rows[0][0].strip())
                self.capacity = int(rows[0][1].strip())

                # Остальные строки: вес и цена
                for row in rows[1:]:
                    if len(row) >= 2:
                        weight = int(row[0].strip())
                        value = int(row[1].strip())
                        self.weights.append(weight)
                        self.values.append(value)

        elif ext == '.txt':
            with open(filename, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                lines = [line.strip() for line in lines if line.strip()]

                if len(lines) == 0:
                    raise ValueError("Файл пуст")

                first_line = lines[0].split()
                if len(first_line) < 2:
                    raise ValueError("Первая строка должна содержать количество и вместимость")

                self.n = int(first_line[0])
                self.capacity = int(first_line[1])

                # Остальные строки: вес и цена
                for line in lines[1:]:
                    parts = line.split()
                    if len(parts) >= 2:
                        weight = int(parts[0])
                        value = int(parts[1])
                        self.weights.append(weight)
                        self.values.append(value)

        else:
            raise ValueError(f"Неподдерживаемый формат файла: {ext}. Поддерживаются .csv и .txt")

    def return_data(self) -> Dict[str, Any]:
        """
        Returns:
            Dict с ключами:
                - 'n': количество предметов
                - 'capacity': вместимость рюкзака
                - 'weights': веса предметов
                - 'values': цены предметов
        """
        return {
            'n': self.n,
            'capacity': self.capacity,
            'weights': self.weights,
            'values': self.values
        }

    def solve_fractional(self) -> Dict[str, Any]:
        """
        Returns:
            Dict с ключами:
                - 'max_value': максимальная стоимость
                - 'items' (List[Dict]): список выбранных предметов, каждый содержит:
                    - 'index': индекс предмета в изначальном списке
                    - 'weight': вес предмета
                    - 'value': стоимость предмета
                    - 'ratio': ценность предмета (weight/value)
                    - 'fraction': доля предмета взятая в рюкзак
                - 'total_weight': общий вес
                - 'time': время выполнения в секундах
        """
        if self.n == 0:
            return {'max_value': 0, 'items': [], 'total_weight': 0}
        start_time = time.perf_counter()

        # Создаем список предметов с индексом, весом, стоимостью и отношением стоимость/вес
        items = []
        for i in range(self.n):
            ratio = self.values[i] / self.weights[i] if self.weights[i] > 0 else 0
            items.append({
                'index': i,
                'weight': self.weights[i],
                'value': self.values[i],
                'ratio': ratio,
                'fraction': 0.0  # доля предмета, взятого в рюкзак
            })

        # Сортируем по убыванию отношения стоимость/вес
        items.sort(key=lambda x: x['ratio'], reverse=True)

        total_value = 0.0
        current_weight = 0
        selected_items = []

        for item in items:
            if current_weight + item['weight'] <= self.capacity:
                # Берем предмет целиком
                item['fraction'] = 1.0
                current_weight += item['weight']
                total_value += item['value']
                selected_items.append(item)
            else:
                # Берем дробную часть предмета
                remaining_capacity = self.capacity - current_weight
                fraction = remaining_capacity / item['weight']
                item['fraction'] = fraction
                total_value += item['value'] * fraction
                current_weight += remaining_capacity
                selected_items.append(item)
                break  # Рюкзак заполнен

        end_time = time.perf_counter()
        return {
            'max_value': total_value,
            'items': selected_items,
            'total_weight': current_weight,
            'time': end_time - start_time
        }

    def solve_dp(self) -> Dict[str, Any]:
        """
        Returns:
            Dict с ключами:
                - 'max_value': максимальная стоимость
                - 'items' (List[Dict]): список выбранных предметов, каждый содержит:
                    - 'index': индекс предмета в изначальном списке
                    - 'weight': вес предмета
                    - 'value': стоимость предмета
                - 'total_weight': общий вес
                - 'time': время выполнения в секундах
        """

        start_time = time.time()

        # Создаем таблицу DP размером (n+1) x (capacity+1)
        dp = [[0] * (self.capacity + 1) for _ in range(self.n + 1)]

        # Заполняем таблицу DP
        for i in range(0, self.n):
            dp_i = i+1 # для понимания - строка таблицы 1 соответствует предмету 0
            for w in range(1, self.capacity + 1):
                if self.weights[i] <= w:
                    dp[dp_i][w] = max(
                        dp[dp_i - 1][w],
                        dp[dp_i - 1][w - self.weights[i]] + self.values[i]
                    )
                else:
                    dp[dp_i][w] = dp[dp_i - 1][w]

        # Восстанавливаем выбранные предметы
        selected_items = []
        w = self.capacity
        total_weight = 0
        for i in range(self.n-1, -1, -1): # n-1, ..., 2, 1, 0
            dp_i = i+1
            if dp[dp_i][w] != dp[dp_i - 1][w]:
                # Предмет i-1 был взят
                weight = self.weights[i]
                value = self.values[i]
                selected_items.append({
                                    'index': i,
                                    'weight': weight,
                                    'value':  value
                })
                total_weight += weight
                w -= weight
            if w == 0:
                break

        # Разворачиваем список для правильного порядка
        selected_items.reverse()

        return {
            'max_value': dp[self.n][self.capacity],
            'items': selected_items,
            'total_weight': total_weight,
            'time': time.time() - start_time
        }