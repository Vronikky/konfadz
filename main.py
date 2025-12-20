import sys
import argparse
from typing import Dict, Any
from lark import Lark, Transformer, UnexpectedInput
import yaml

# Грамматика Lark для учебного конфигурационного языка
grammar = r"""
    start: (const_decl | COMMENT)* 

    const_decl: NAME "=" const_expr    
    const_expr: value | const_eval
    const_eval: "^" "(" NAME ")"

    value: NUMBER | array

    array: "[" [value ("," value)*] "]"

    NAME: /[_a-zA-Z][_a-zA-Z0-9]*/
    COMMENT: /%[^\n]*/
    NUMBER: /-?(\d+(\.\d*)?|\.\d+)([eE][-+]?\d+)?/

    %import common.WS
    %ignore WS
    %ignore COMMENT 
"""


class ConfTransformer(Transformer):
    def __init__(self):
        super().__init__()
        self.constants: Dict[str, Any] = {} # словарь для хранения

    def start(self, items):
        return self.constants  # Возвращаем ВСЕ константы

    def const_decl(self, items):
        name = items[0]
        value = items[1]
        self.constants[name] = value
        return name, value  # Возвращаем имя и значение

    def const_expr(self, items):
        return items[0]

    def const_eval(self, items):
        name = items[0]
        if name not in self.constants:
            raise ValueError(f"константа {name} не определена")
        return self.constants[name]

    def NUMBER(self, token):
        num_str = token.value
        # Проверяем, содержит ли число e
        if 'e' in num_str.lower():
            return float(num_str)
        # Проверяем, содержит ли число точку
        if '.' in num_str:
            return float(num_str)
        else:
            return int(num_str)

    def array(self, items):
        # Фильтруем None значения (пустой массив даст пустой список)
        result = [item for item in items if item is not None]
        return result

    def NAME(self, token):
        return token.value

    def value(self, items):
        return items[0]

#
class ConfError(Exception):
    def __init__(self, message: str, line: int = None, col: int = None):
        if line is not None and col is not None:
            message = f"Ошибка в строке {line}, позиция {col}: {message}"
        super().__init__(message)

#
def parse_config(config_text: str) -> Dict[str, Any]:
    parser = Lark(grammar, start='start', parser='lalr')
    try:
        tree = parser.parse(config_text)
        transformer = ConfTransformer()
        config_dict = transformer.transform(tree)
        return config_dict
    except UnexpectedInput as e:
        line, col = e.line, e.column
        context = e.get_context(config_text)
        raise ConfError(f"Синтаксическая ошибка:\n{context}", line, col)
    except Exception as e:  # Ловим исключения
        raise ConfError(str(e))

# Конвертирует входной текст конфигурации в YAML
def convert_to_yaml(config_dict: Dict[str, Any]) -> str:
    return yaml.dump(config_dict, default_flow_style=False, allow_unicode=True, sort_keys=False)

#
def main():
    parser = argparse.ArgumentParser(description='Преобразует файлы учебного конфигурационного языка в YAML')
    parser.add_argument('input_file', help='Путь к входному файлу с конфигурацией (.conf)' )
    args = parser.parse_args()
    try:
        with open(args.input_file, 'r', encoding='utf-8') as f:
            config_text = f.read()

        config_dict = parse_config(config_text)
        yaml_output = convert_to_yaml(config_dict)
        print(yaml_output, end='')

    except FileNotFoundError:
        print(f"Ошибка: Файл '{args.input_file}' не найден", file=sys.stderr)
        sys.exit(1)
    except ConfError as e:
        print(f"Ошибка конфигурации: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Неожиданная ошибка: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()