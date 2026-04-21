import time
from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timedelta

# --- 1. Enum для технологічного стеку ---
class TechStack(Enum):
    PYTHON = "Python"
    JAVASCRIPT = "JavaScript"
    DESIGN = "UI/UX Design"
    MARKETING = "Digital Marketing"

# --- 2. Базовий клас проєкту (з використанням специфіки захищеного атрибуту) ---
@dataclass
class Project:
    name: str
    stack: TechStack
    deadline: datetime
    
    def __post_init__(self):
        self._price = 0.0  # Захищений атрибут
        self.status = "Active"

    def calculate_price(self):
        return self._price

    # Магічний метод __str__ для гарного виводу
    def __str__(self):
        return f"Проєкт: '{self.name}' ({self.stack.value}) | Ціна: {self.calculate_price()} | Статус: {self.status}"

    # Магічний метод __repr__ для колекцій
    def __repr__(self):
        return f"Project(name='{self.name}', price={self.calculate_price()})"

    # Перевантаження порівняння (за прибутковістю)
    def __lt__(self, other):
        return self.calculate_price() < other.calculate_price()

    # --- ЗАВДАННЯ 1: Математика бізнесу ---
    # Логіка: додавання числа до проєкту збільшує його ціну (сервісний збір),
    # а додавання двох проєктів повертає їх сумарну вартість.
    def __add__(self, other):
        if isinstance(other, (int, float)):
            self._price += float(other)
            return self
        elif isinstance(other, Project):
            return self.calculate_price() + other.calculate_price()
        return NotImplemented

# --- 3. Нащадки проєкту ---
class HourlyProject(Project):
    def __init__(self, name, stack, deadline, hours, rate):
        super().__init__(name, stack, deadline)
        self.hours = hours
        self.rate = rate
        self._price = hours * rate

    def calculate_price(self):
        return self.hours * self.rate

class FixedPriceProject(Project):
    def __init__(self, name, stack, deadline, price):
        super().__init__(name, stack, deadline)
        self._price = price

# --- 4. Контекстний менеджер для експорту інвойсу ---
class InvoiceContext:
    def __init__(self, project: Project, timeout=2):
        self.project = project
        self.timeout = timeout
        self.start_time = None

    def __enter__(self):
        print(f"\n[System] Початок генерації інвойсу для '{self.project.name}'...")
        self.start_time = time.time()
        return self.project

    def __exit__(self, exc_type, exc_val, exc_tb):
        end_time = time.time()
        duration = end_time - self.start_time
        
        # --- ЗАВДАННЯ 3: Сценарій Time-Out ---
        if duration > self.timeout:
            self.project.status = "Expired"
            print(f"[Warning] Перевищено ліміт часу ({duration:.2f}с). Статус проєкту: EXPIRED")
        elif exc_type:
            print(f"[Error] Помилка експорту: {exc_val}. Скасовано.")
        else:
            print(f"[System] Інвойс успішно експортовано за {duration:.2f}с.")
        return True

# --- 5. Клас-менеджер (Композиція) ---
class FreelanceDashboard:
    def __init__(self):
        self.__projects = []

    def add_project(self, project: Project):
        self.__projects.append(project)

    # --- ЗАВДАННЯ 2: Обмеження ітерації ---
    # Ітерація видає проєкти від найдешевших до найдорожчих
    def __iter__(self):
        sorted_projects = sorted(self.__projects, key=lambda p: p.calculate_price())
        return iter(sorted_projects)

    def __len__(self):
        return len(self.__projects)

# --- Демонстрація роботи ---
if __name__ == "__main__":
    # Створення об'єктів
    p1 = HourlyProject("Web App", TechStack.PYTHON, datetime(2026, 5, 1), 40, 50) # 2000
    p2 = FixedPriceProject("Logo Design", TechStack.DESIGN, datetime(2026, 4, 25), 500)
    p3 = FixedPriceProject("SEO Audit", TechStack.MARKETING, datetime(2026, 6, 1), 1200)

    dashboard = FreelanceDashboard()
    dashboard.add_project(p1)
    dashboard.add_project(p2)
    dashboard.add_project(p3)

    print("--- 1. Перевірка математики та порівняння ---")
    print(f"Сума двох проєктів (p1+p2): {p1 + p2}")
    p2 + 100 # Додаємо сервісний збір 100
    print(f"Ціна p2 після збору: {p2.calculate_price()}")
    print(f"Чи p1 дорожчий за p2? {p1 > p2}")

    print("\n--- 2. Ітерація (сортування за ціною) ---")
    for proj in dashboard:
        print(proj)

    print("\n--- 3. Контекстний менеджер (нормальна робота) ---")
    with InvoiceContext(p1) as p:
        time.sleep(0.5)
        print(f"Обробка проєкту: {p.name}")

    print("\n--- 4. Контекстний менеджер (Time-Out сценарій) ---")
    with InvoiceContext(p3, timeout=1) as p:
        print(f"Тривала генерація інвойсу для {p.name}...")
        time.sleep(1.5) # Імітація затримки

    print(f"\nФінальний стан p3: {p3}")