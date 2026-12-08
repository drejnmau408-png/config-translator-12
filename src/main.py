import sys
import os
import re
import json
import argparse
from lark import Lark, Transformer

# ============ ГРАММАТИКА ЯЗЫКА (ВАРИАНТ 12) ============
grammar = r"""
    start: statement+
    statement: "let" NAME ":=" value ";" -> declaration
             | COMMENT -> comment_stmt
    ?value: dict | string | math | NUMBER
    dict: "{" pair ("," pair)* "}"
    pair: NAME "->" value
    math: ".[" NAME "]."
    string: STRING
    STRING: /@"[^"]*"/
    NAME: /[a-z][a-z0-9_]*/
    NUMBER: /[+-]?\d+/
    COMMENT: /REM.*/
    %import common.WS
    %ignore WS
"""

# ============ ПРЕОБРАЗОВАТЕЛЬ ============
class TreeToDict(Transformer):
    def __init__(self):
        super().__init__()
        self.vars = {}
        self.comments = []

    def start(self, items):
        # Собираем только объявления в result
        result = {}
        for item in items:
            if isinstance(item, tuple):
                result[item[0]] = item[1]
        
        # Если были комментарии, добавляем их в конец
        if self.comments:
            result["_comments"] = self.comments
            
        return result

    def declaration(self, items):
        name = str(items[0])
        value = items[1]
        self.vars[name] = value
        return (name, value)

    def comment_stmt(self, items):
        # Сохраняем текст комментария
        self.comments.append(str(items[0]))
        return None

    def dict(self, items):
        return dict(items)

    def pair(self, items):
        return (str(items[0]), items[1])

    def string(self, items):
        return str(items[0])[2:-1]

    def math(self, items):
        var_name = str(items[0])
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

    # Очистка от BOM (комментарии теперь парсятся Ларком!)
    content = content.replace('\ufeff', '')
    content = content.strip()

    lark_parser = Lark(grammar, parser='lalr', start='start')

    if args.stage == 1:
        tree = lark_parser.parse(content)
        print('--- Parse Tree (Stage 1) ---')
        print(tree.pretty())
        return

    tree = lark_parser.parse(content)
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
