import sys
import os
import json
import argparse

def tokenize(text):
    """Лексический анализатор."""
    tokens = []
    i = 0
    while i < len(text):
        char = text[i]
        if char.isspace():
            i += 1
            continue
        if text[i:i+3] == 'REM':
            while i < len(text) and text[i] != '\n':
                i += 1
            continue
        if text[i:i+2] == '@"':
            j = i + 2
            while j < len(text) and text[j] != '"':
                j += 1
            tokens.append(text[i:j+1])
            i = j + 1
            continue
        if text[i:i+2] in (':=', '->'):
            tokens.append(text[i:i+2])
            i += 2
            continue
        if text[i:i+2] in ('.[', '].'):
            tokens.append(text[i:i+2])
            i += 2
            continue
        if char in '{};,.':
            tokens.append(char)
            i += 1
            continue
        if char.isalnum() or char == '_':
            j = i
            while j < len(text) and (text[j].isalnum() or text[j] == '_'):
                j += 1
            tokens.append(text[i:j])
            i = j
            continue
        i += 1
    return tokens

class Parser:
    """Синтаксический анализатор."""
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.vars = {}

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected=None):
        token = self.peek()
        if expected and token != expected:
            print(f'Error: expected {expected}, got {token}')
            sys.exit(1)
        self.pos += 1
        return token

    def parse(self):
        result = {}
        while self.peek() is not None:
            if self.peek() == 'let':
                self.consume('let')
                name = self.consume()
                self.consume(':=')
                value = self.parse_value()
                self.consume(';')
                result[name] = value
                self.vars[name] = value
            else:
                print(f'Error: unexpected token {self.peek()}')
                sys.exit(1)
        return result

    def parse_value(self):
        token = self.peek()
        if token == '{':
            return self.parse_dict()
        elif token == '.[':
            return self.parse_math()
        elif token.startswith('@"') and token.endswith('"'):
            self.consume()
            return token[2:-1]
        elif token.isdigit():
            self.consume()
            return int(token)
        elif token in self.vars:
            self.consume()
            return self.vars[token]
        else:
            print(f'Error: unknown value {token}')
            sys.exit(1)

    def parse_dict(self):
        self.consume('{')
        table = {}
        while self.peek() != '}':
            key = self.consume()
            self.consume('->')
            value = self.parse_value()
            table[key] = value
            if self.peek() == ',':
                self.consume(',')
        self.consume('}')
        return table

    def parse_math(self):
        self.consume('.[')
        var_name = self.consume()
        self.consume('].')
        if var_name in self.vars:
            return self.vars[var_name]
        else:
            print(f'Error: variable {var_name} not found')
            sys.exit(1)

def main():
    """Точка входа с поддержкой этапов."""
    parser = argparse.ArgumentParser()
    parser.add_argument("file", help="Input file")
    parser.add_argument("--stage", type=int, choices=[1, 2, 3], help="Stage to run")
    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f'Error: file {args.file} not found.')
        sys.exit(1)
        
    with open(args.file, 'r', encoding='utf-8') as f:
        content = f.read()

    tokens = tokenize(content)
    if args.stage == 1:
        print('--- Tokens (Stage 1) ---')
        for t in tokens:
            print(t)
        return

    p = Parser(tokens)
    data = p.parse()
    if args.stage == 2:
        print('--- Parsed Data (Stage 2) ---')
        print(data)
        return

    print('--- JSON Output (Stage 3) ---')
    print(json.dumps(data, indent=4, ensure_ascii=False))

if __name__ == '__main__':
    main()
