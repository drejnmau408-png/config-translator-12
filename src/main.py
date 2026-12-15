import sys
import json
import argparse
from lark import Lark, Transformer

grammar = r"""
    start: statement+
    statement: NAME ":=" value ";" -> declaration
             | COMMENT -> comment_stmt
    ?value: dict | string | math | NUMBER
    dict: "{" pair ("," pair)* "}"
    pair: NAME "=>" value
    math: ".[" NAME "]."
    string: STRING
    STRING: /@"[^"]*"/
    NAME: /[a-z][a-z0-9_]*/
    NUMBER: /0[o0][0-7]+/
    COMMENT: /REM.*/
    %import common.WS
    %ignore WS
"""

class TreeToDict(Transformer):
    def __init__(self):
        super().__init__()
        self.vars = {}
        self.comments = []

    def start(self, items):
        result = {}
        for item in items:
            if isinstance(item, tuple):
                result[item[0]] = item[1]
        if self.comments:
            result["_comments"] = self.comments
        return result

    def declaration(self, items):
        name = str(items[0])
        value = items[1]
        self.vars[name] = value
        return (name, value)

    def comment_stmt(self, items):
        self.comments.append(str(items[0]).strip())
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
        raise ValueError(f"Variable '{var_name}' not found")

    def NUMBER(self, token):
        return int(str(token), 8)

    def NAME(self, token):
        return str(token)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", nargs="?", help="Input file (optional)")
    parser.add_argument("--output", help="Output JSON file (optional)")
    args = parser.parse_args()

    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            content = f.read()
    else:
        content = sys.stdin.read()

    content = content.replace("\ufeff", "").strip()

    lark_parser = Lark(grammar, parser="lalr", start="start")
    tree = lark_parser.parse(content)
    transformer = TreeToDict()
    data = transformer.transform(tree)

    json_text = json.dumps(data, indent=4, ensure_ascii=False)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(json_text)
    else:
        print(json_text)

if __name__ == "__main__":
    main()
