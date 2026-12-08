import sys
import os
import importlib.util

# Подгружаем main.py
file_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src', 'main.py'))
spec = importlib.util.spec_from_file_location("main", file_path)
main_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main_module)

Lark = main_module.Lark
grammar = main_module.grammar
TreeToDict = main_module.TreeToDict

def parse_text(text):
    parser = Lark(grammar, parser='lalr', start='start')
    tree = parser.parse(text)
    transformer = TreeToDict()
    return transformer.transform(tree)

def test_simple_let():
    result = parse_text("let x := 10;")
    assert result['x'] == 10

def test_dict():
    result = parse_text("let d := { a -> 1, b -> 2 };")
    assert result['d'] == {'a': 1, 'b': 2}

def test_string():
    result = parse_text('let s := @"hello";')
    assert result['s'] == 'hello'

def test_math():
    result = parse_text("let a := 5; let b := .[a].;")
    assert result['b'] == 5

if __name__ == '__main__':
    test_simple_let()
    test_dict()
    test_string()
    test_math()
    print("All tests passed!")
