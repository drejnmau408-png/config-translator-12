import sys
import os
import re
import json
import argparse
from lark import Lark, Transformer, v_args

# ============ ГРАММАТИКА ЯЗЫКА (ВАРИАНТ 12) ============
grammar = r"""
    start: statement+
    statement: "let" NAME ":=" value ";"
    ?value: dict | string | math | NUMBER
    dict: "{" pair ("," pair)* "}"
    pair: NAME "->" value
    math: ".[" NAME "]."
    string: STRING
    STRING: /@"[^"]*"/
    NAME: /[a-zA-Zа-яА-Я_][a-zA-Zа-яА-Я0-9_]*/
    NUMBER: /[+-]?\d+/
    %import common.WS
    %ignore WS
"""

# ============ ПРЕОБРАЗОВАТЕЛЬ ============
class TreeToDict(Transformer):
    def __init__(self):
        super().__init__()
        self.vars = {}  # Хранилище для переменных

    def start(self, items):
        return dict(items)

    def statement(self, items):
        name = str(items[0])
        value = items[1]
        self.vars[name] = value  # Запоминаем переменную
        return (name, value)

    def dict(self, items):
        return dict(items)

    def pair(self, items):
        return (str(items[0]), items[1])

    def string(self, items):
        # Убираем @" и " по краям
        return str(items[0])[2:-1]

    def math(self, items):
        var_name = str(items[0])
        # Берем значение из памяти, если нет - ошибка
        if var_name in self.vars:
            return self.vars[var_name]
        else:
            raise ValueError(f"Variable '{var_name}' not found")

    def NUMBER(self, token):
        return int(token)

    def NAME(self, token):
        return str(token)

# ============ ГЛАВНАЯ ФУНКЦИЯ ============
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", help="Input file")
    parser.add_argument("--stage", type=int, choices=[1, 2, 3], help="Stage to run")
    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f'Error: file {args.file} not found.')
        sys.exit(1)
        
    with open(args.file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Очистка от BOM и комментариев REM
    content = content.replace('\ufeff', '')
    content = re.sub(r'REM.*', '', content)
    content = content.strip()

    lark_parser = Lark(grammar, parser='lalr', start='start')

    if args.stage == 1:
        tree = lark_parser.parse(content)
        print('--- Parse Tree (Stage 1) ---')
        print(tree.pretty())
        return

    tree = lark_parser.parse(content)
    # Важно: используем один экземпляр трансформера, чтобы self.vars сохранялся
    transformer = TreeToDict()
    data = transformer.transform(tree)
    
    if args.stage == 2:
        print('--- Parsed Data (Stage 2) ---')
        print(data)
        return

    print('--- JSON Output (Stage 3) ---')
    print(json.dumps(data, indent=4, ensure_ascii=False))

if __name__ == '__main__':
    main()
