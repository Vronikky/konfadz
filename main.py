import argparse
import sys
import yaml
from typing import Any, Dict, List, Union
from lark import Lark, Transformer, Tree
from pyexpat.errors import messages

grammar = r"""
    start: (const_decl | COMMENT)* 
    
    const_decl: NAME "=" value
    const_eval: "^" "(" NAME ")" 
    
    value: NUMBER | array | const_eval
    array: "[" [value ("," value)*] "]"
    
    NAME: /[_a-zA-Z][_a-zA-Z0-9]*/
    COMMENT: /%[^\n]*/
    NUMBER: /-?(\d+|\d.\d*|\.\d+)([eE][-+]?\d+)?/ 
    %import common.SIGNED_NUMBER
    %import common.WS
    %ignore WS
    %ignore COMMENT 
"""
# Инициализация Lark парсера
config_parser = Lark(grammar)

class ConfTransformer(Transformer):
    def __int__(self):
        super().__init__()
        self.constants = {}
    def start(self, items):
        return self.constants
    def const_decl(self, items):
        name = items[0].value
        value = items[1]
        self.constants[name] = value
        return name, value
    def NUMBER(self, token):
        num_str = token.value
        if '.' in num_str or 'e' in num_str.lower():
            try:
                return float(num_str)
            except ValueError:
                return num_str
        try:
            return int(num_str)
        except ValueError:
            return num_str
    def array(self, items):
        return list(items)
    def NAME(self, token):
        return token.value

class ConfError(Exception):
    def __init__(self, messages: str, line: int = None, col: int =None):
        if line is not None and col is not None:
            messages = f"error in {line}, position {col}: {messages}"
        super().__init__(messages)

def parsingconf(config_text: str) -> Dict[str, Any]:
    parser = config_parser
def convertToyaml(config_text:dict) -> str:
    return yaml.dump(config_text, )
def main():
    parser = argparse.ArgumentParser(description='Конвертер учебного конфигурационного языка')
    parser.add_argument('input_file', help='путь к файлу')
    args = parser.parse_args()
    try:
        with open(args.input_file, 'r', encoding='utf-8') as f:
            config_text = f.read()
        yaml_output = convertToyaml(config_text)
        print(yaml_output)


if __name__ == "__main__":
    main()