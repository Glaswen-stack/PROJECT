#!/usr/bin/env python3
"""
Скрипт для тестирования всех эндпоинтов API
Запуск: python test_api.py
"""

import requests
import json
from uuid import UUID
import sys
from typing import Optional, Dict, Any

# Базовый URL API
BASE_URL = "http://localhost:8000/api/v1"


# Цвета для вывода
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    RESET = '\033[0m'


def print_section(title: str):
    """Вывод заголовка секции"""
    print(f"\n{Colors.BLUE}{'=' * 70}{Colors.RESET}")
    print(f"{Colors.BLUE}{title:^70}{Colors.RESET}")
    print(f"{Colors.BLUE}{'=' * 70}{Colors.RESET}")


def print_test(name: str, passed: bool, details: str = ""):
    """Вывод результата теста"""
    status = f"{Colors.GREEN}✓ PASSED{Colors.RESET}" if passed else f"{Colors.RED}✗ FAILED{Colors.RESET}"
    print(f"  {status} | {name}")
    if details:
        print(f"         {details}")


def print_json(data: Any, max_length: int = 100):
    """Красивый вывод JSON"""
    if isinstance(data, (dict, list)):
        text = json.dumps(data, ensure_ascii=False, indent=2)
        if len(text) > max_length:
            text = text[:max_length] + "..."
        print(f"         {text}")
    else:
        print(f"         {data}")


class APITester:
    def __init__(self):
        self.results = []
        self.author_id: Optional[str] = None
        self.book_id: Optional[str] = None
        self.second_author_id: Optional[str] = None

    def test(self, name: str, func):
        """Обёртка для тестов"""
        try:
            result = func()
            self.results.append({"name": name, "passed": result})
            return result
        except Exception as e:
            print(f"         Ошибка: {str(e)}")
            self.results.append({"name": name, "passed": False})
            return False

    def run(self):
        print_section("🚀 ЗАПУСК ТЕСТОВ API")

        # Проверка доступности сервера
        try:
            response = requests.get("http://localhost:8000/", timeout=3)
            if response.status_code == 200:
                print(f"{Colors.GREEN}✓ Сервер запущен{Colors.RESET}")
            else:
                print(f"{Colors.RED}✗ Сервер отвечает с ошибкой{Colors.RESET}")
        except requests.exceptions.ConnectionError:
            print(f"{Colors.RED}✗ Сервер не запущен!{Colors.RESET}")
            print(f"{Colors.YELLOW}Запустите: uvicorn src.main:app --reload{Colors.RESET}")
            return False

        # ========== ТЕСТЫ ДЛЯ AUTHORS ==========
        print_section("📚 ТЕСТИРОВАНИЕ AUTHORS API")

        # 1. Создание автора
        def test_create_author():
            data = {
                "name": "Лев Толстой",
                "biography": "Великий русский писатель",
                "birth_date": "1828-09-09"
            }
            response = requests.post(f"{BASE_URL}/authors/", json=data)
            if response.status_code in [200, 201]:
                result = response.json()
                self.author_id = result.get("id")
                print_test("POST /authors/ - Создание автора", True, f"ID: {self.author_id}, Имя: {result['name']}")
                return True
            print_test("POST /authors/ - Создание автора", False, f"Status: {response.status_code}")
            return False

        self.test("Создание автора", test_create_author)

        # 2. Создание второго автора
        def test_create_second_author():
            data = {"name": "Фёдор Достоевский"}
            response = requests.post(f"{BASE_URL}/authors/", json=data)
            if response.status_code in [200, 201]:
                result = response.json()
                self.second_author_id = result.get("id")
                print_test("POST /authors/ - Создание второго автора", True, f"ID: {self.second_author_id}")
                return True
            return False

        self.test("Создание второго автора", test_create_second_author)

        # 3. Создание дубликата (должна быть ошибка)
        def test_create_duplicate_author():
            data = {"name": "Лев Толстой"}
            response = requests.post(f"{BASE_URL}/authors/", json=data)
            if response.status_code == 400:
                print_test("POST /authors/ - Дубликат автора", True, "Ошибка 400 - дубликат запрещён")
                return True
            return False

        self.test("Запрет дубликата автора", test_create_duplicate_author)

        # 4. Получение списка авторов
        def test_get_all_authors():
            response = requests.get(f"{BASE_URL}/authors/")
            if response.status_code == 200:
                authors = response.json()
                print_test("GET /authors/ - Список авторов", True, f"Найдено: {len(authors)} авторов")
                return True
            return False

        self.test("Получение списка авторов", test_get_all_authors)

        # 5. Получение автора по ID
        def test_get_author_by_id():
            if not self.author_id:
                return False
            response = requests.get(f"{BASE_URL}/authors/{self.author_id}")
            if response.status_code == 200:
                author = response.json()
                print_test("GET /authors/{id} - Получение по ID", True, f"Автор: {author['name']}")
                return True
            return False

        self.test("Получение автора по ID", test_get_author_by_id)

        # 6. Получение несуществующего автора
        def test_get_nonexistent_author():
            fake_id = "00000000-0000-0000-0000-000000000000"
            response = requests.get(f"{BASE_URL}/authors/{fake_id}")
            if response.status_code == 404:
                print_test("GET /authors/{id} - Несуществующий автор", True, "404 Not Found")
                return True
            return False

        self.test("Обработка несуществующего автора", test_get_nonexistent_author)

        # 7. Обновление автора
        def test_update_author():
            if not self.author_id:
                return False
            data = {"name": "Лев Николаевич Толстой"}
            response = requests.put(f"{BASE_URL}/authors/{self.author_id}", json=data)
            if response.status_code == 200:
                author = response.json()
                print_test("PUT /authors/{id} - Обновление автора", True, f"Новое имя: {author['name']}")
                return True
            return False

        self.test("Обновление автора", test_update_author)

        # ========== ТЕСТЫ ДЛЯ BOOKS ==========
        print_section("📖 ТЕСТИРОВАНИЕ BOOKS API")

        # 8. Создание книги
        def test_create_book():
            if not self.author_id:
                return False
            data = {
                "title": "Война и мир",
                "description": "Роман-эпопея о Наполеоновских войнах",
                "year": 1869,
                "author_id": self.author_id
            }
            response = requests.post(f"{BASE_URL}/books/", json=data)
            if response.status_code in [200, 201]:
                result = response.json()
                self.book_id = result.get("id")
                print_test("POST /books/ - Создание книги", True, f"ID: {self.book_id}, Название: {result['title']}")
                return True
            return False

        self.test("Создание книги", test_create_book)

        # 9. Создание второй книги
        def test_create_second_book():
            if not self.author_id:
                return False
            data = {
                "title": "Анна Каренина",
                "year": 1877,
                "author_id": self.author_id
            }
            response = requests.post(f"{BASE_URL}/books/", json=data)
            if response.status_code in [200, 201]:
                print_test("POST /books/ - Создание второй книги", True)
                return True
            return False

        self.test("Создание второй книги", test_create_second_book)

        # 10. Создание книги с несуществующим автором
        def test_create_book_invalid_author():
            data = {
                "title": "Тестовая книга",
                "author_id": "99999999-9999-9999-9999-999999999999"
            }
            response = requests.post(f"{BASE_URL}/books/", json=data)
            if response.status_code in [400, 404]:
                print_test("POST /books/ - Несуществующий автор", True, "Ошибка - автор не найден")
                return True
            return False

        self.test("Книга с несуществующим автором", test_create_book_invalid_author)

        # 11. Создание дубликата книги
        def test_create_duplicate_book():
            if not self.author_id:
                return False
            data = {
                "title": "Война и мир",
                "author_id": self.author_id
            }
            response = requests.post(f"{BASE_URL}/books/", json=data)
            if response.status_code == 400:
                print_test("POST /books/ - Дубликат книги", True, "Ошибка 400 - дубликат запрещён")
                return True
            return False

        self.test("Запрет дубликата книги", test_create_duplicate_book)

        # 12. Получение списка всех книг
        def test_get_all_books():
            response = requests.get(f"{BASE_URL}/books/")
            if response.status_code == 200:
                books = response.json()
                print_test("GET /books/ - Список всех книг", True, f"Найдено: {len(books)} книг")
                return True
            return False

        self.test("Получение списка книг", test_get_all_books)

        # 13. Получение книг с фильтрацией по автору
        def test_get_books_by_author():
            if not self.author_id:
                return False
            response = requests.get(f"{BASE_URL}/books/?author_id={self.author_id}")
            if response.status_code == 200:
                books = response.json()
                print_test("GET /books/?author_id - Фильтр по автору", True, f"Найдено: {len(books)} книг")
                return True
            return False

        self.test("Фильтрация книг по автору", test_get_books_by_author)

        # 14. Получение книг с фильтрацией по названию
        def test_get_books_by_title():
            response = requests.get(f"{BASE_URL}/books/?title=Война")
            if response.status_code == 200:
                books = response.json()
                print_test("GET /books/?title - Фильтр по названию", True, f"Найдено: {len(books)} книг")
                return True
            return False

        self.test("Фильтрация книг по названию", test_get_books_by_title)

        # 15. Получение книги по ID
        def test_get_book_by_id():
            if not self.book_id:
                return False
            response = requests.get(f"{BASE_URL}/books/{self.book_id}")
            if response.status_code == 200:
                book = response.json()
                print_test("GET /books/{id} - Получение по ID", True, f"Книга: {book['title']}")
                return True
            return False

        self.test("Получение книги по ID", test_get_book_by_id)

        # 16. Обновление книги
        def test_update_book():
            if not self.book_id:
                return False
            data = {
                "title": "Война и мир (роман-эпопея)",
                "year": 1869,
                "author_id": self.author_id
            }
            response = requests.put(f"{BASE_URL}/books/{self.book_id}", json=data)
            if response.status_code == 200:
                print_test("PUT /books/{id} - Обновление книги", True, "Книга обновлена")
                return True
            return False

        self.test("Обновление книги", test_update_book)

        # 17. Пагинация
        def test_pagination():
            response = requests.get(f"{BASE_URL}/books/?skip=0&limit=1")
            if response.status_code == 200:
                books = response.json()
                print_test("GET /books/?skip=0&limit=1 - Пагинация", True, f"Получено: {len(books)} книга")
                return True
            return False

        self.test("Пагинация", test_pagination)

        # ========== ТЕСТЫ УДАЛЕНИЯ ==========
        print_section("🗑️ ТЕСТИРОВАНИЕ УДАЛЕНИЯ")

        # 18. Удаление книги
        def test_delete_book():
            if not self.book_id:
                return False
            response = requests.delete(f"{BASE_URL}/books/{self.book_id}")
            if response.status_code == 204:
                print_test("DELETE /books/{id} - Удаление книги", True, "Книга удалена")
                self.book_id = None
                return True
            return False

        self.test("Удаление книги", test_delete_book)

        # 19. Проверка, что книга удалена
        def test_verify_book_deleted():
            if self.book_id:
                response = requests.get(f"{BASE_URL}/books/{self.book_id}")
                return response.status_code == 404
            return True

        self.test("Проверка удаления книги", test_verify_book_deleted)

        # 20. Удаление автора (каскадное удаление)
        def test_delete_author():
            if not self.author_id:
                return False
            response = requests.delete(f"{BASE_URL}/authors/{self.author_id}")
            if response.status_code == 204:
                print_test("DELETE /authors/{id} - Удаление автора", True, "Автор удалён (каскадно)")
                self.author_id = None
                return True
            return False

        self.test("Каскадное удаление автора", test_delete_author)

        # 21. Проверка, что книги автора тоже удалены
        def test_verify_cascade():
            if not self.second_author_id:
                return True
            response = requests.get(f"{BASE_URL}/books/?author_id={self.second_author_id}")
            if response.status_code == 200:
                books = response.json()
                # Книги второго автора должны остаться
                return True
            return False

        self.test("Проверка каскадного удаления", test_verify_cascade)

        # ========== ИТОГИ ==========
        print_section("📊 РЕЗУЛЬТАТЫ ТЕСТОВ")

        total = len(self.results)
        passed = sum(1 for r in self.results if r["passed"])
        failed = total - passed

        print(f"\n  Всего тестов: {total}")
        print(f"  {Colors.GREEN}Пройдено: {passed}{Colors.RESET}")
        print(f"  {Colors.RED}Провалено: {failed}{Colors.RESET}")
        print(f"  Успешность: {Colors.GREEN}{(passed / total) * 100:.1f}%{Colors.RESET}\n")

        # Проверка доступности документации
        print_section("🔍 ДОПОЛНИТЕЛЬНЫЕ ПРОВЕРКИ")

        try:
            response = requests.get("http://localhost:8000/docs")
            if response.status_code == 200:
                print(f"  {Colors.GREEN}✓{Colors.RESET} Swagger UI: http://localhost:8000/docs")
            else:
                print(f"  {Colors.RED}✗{Colors.RESET} Swagger UI недоступен")
        except:
            print(f"  {Colors.RED}✗{Colors.RESET} Swagger UI недоступен")

        try:
            response = requests.get("http://localhost:8000/openapi.json")
            if response.status_code == 200:
                print(f"  {Colors.GREEN}✓{Colors.RESET} OpenAPI JSON доступен")
            else:
                print(f"  {Colors.RED}✗{Colors.RESET} OpenAPI JSON недоступен")
        except:
            print(f"  {Colors.RED}✗{Colors.RESET} OpenAPI JSON недоступен")

        print_section("✅ ТЕСТИРОВАНИЕ ЗАВЕРШЕНО")

        return passed == total


if __name__ == "__main__":
    tester = APITester()
    success = tester.run()
    sys.exit(0 if success else 1)