#!/usr/bin/env python3
import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from main import parse_config, ConfError

class TestConfigParser(unittest.TestCase):
    # тесты парсера

    def test_basic_numbers(self):
        # Базовые числа: целые, отрицательные, дробные
        self.assertEqual(parse_config("x = 123"), {"x": 123})
        self.assertEqual(parse_config("x = -5"), {"x": -5})
        self.assertEqual(parse_config("x = 3.14"), {"x": 3.14})
        self.assertEqual(parse_config("x = .5"), {"x": 0.5})

    def test_scientific_notation(self):
        # числа с e
        self.assertEqual(parse_config("x = 1e10"), {"x": 1e10})
        self.assertEqual(parse_config("x = 1e-5"), {"x": 1e-5})
        self.assertEqual(parse_config("x = 2.5e3"), {"x": 2500.0})

    def test_arrays(self):
        #Массивы чисел
        self.assertEqual(parse_config("arr = [1, 2, 3]"), {"arr": [1, 2, 3]})
        self.assertEqual(parse_config("arr = []"), {"arr": []})
        self.assertEqual(parse_config("arr = [1, 2.5, 3]"), {"arr": [1, 2.5, 3]})

    def test_nested_arrays(self):
        # Вложенные массивы
        self.assertEqual(parse_config("matrix = [[1, 2], [3, 4]]"), {"matrix": [[1, 2], [3, 4]]})
        self.assertEqual(parse_config("deep = [[[1]], [[2]]]"), {"deep": [[[1]], [[2]]]})

    def test_constants(self):
        # Объявление и использование констант
        result = parse_config("base = 100\ntotal = ^(base)")
        self.assertEqual(result, {"base": 100, "total": 100})

        result = parse_config("x = 3.14\ny = 2.5\nresult = ^(x)")
        self.assertEqual(result, {"x": 3.14, "y": 2.5, "result": 3.14})

    def test_comments(self):
        # Комментарии
        self.assertEqual(parse_config("% комментарий\nx = 8080"), {"x": 8080})
        self.assertEqual(parse_config("x = 8080 % комментарий"), {"x": 8080})

    def test_variable_names(self):
        # Имена переменных
        self.assertEqual(parse_config("_private = 1"), {"_private": 1})
        self.assertEqual(parse_config("normal_name = 2"), {"normal_name": 2})
        self.assertEqual(parse_config("name_with_123 = 3"), {"name_with_123": 3})
        self.assertEqual(parse_config("UPPER_CASE = 4"), {"UPPER_CASE": 4})

    def test_syntax_errors(self):
        # Синтаксические ошибки
        # Неправильное имя
        with self.assertRaises(ConfError):
            parse_config("123bad = 5")

        # Незакрытая скобка константы
        with self.assertRaises(ConfError):
            parse_config("x = ^(unclosed")

        # Незакрытый массив
        with self.assertRaises(ConfError):
            parse_config("arr = [1, 2")

        # Лишняя запятая
        with self.assertRaises(ConfError):
            parse_config("arr = [1, 2,]")

    def test_unknown_constant(self):
        # Неизвестная константа
        with self.assertRaises(ConfError):
            parse_config("x = ^(unknown)")

def run_tests():
    # запуск тестов
    print("ТЕСТИРОВАНИЕ КОНФИГУРАЦИОННОГО ПАРСЕРА")

    suite = unittest.TestLoader().loadTestsFromTestCase(TestConfigParser)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    if result.wasSuccessful():
        print("ВСЕ ТЕСТЫ УСПЕШНО ПРОЙДЕНЫ")
    else:
        print("ЕСТЬ ОШИБКИ")
        print(f"Пройдено: {result.testsRun - len(result.errors) - len(result.failures)}/{result.testsRun}")
        if result.failures:
            print(f"Сбои: {len(result.failures)}")
        if result.errors:
            print(f"Ошибки: {len(result.errors)}")
    return result.wasSuccessful()

if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)