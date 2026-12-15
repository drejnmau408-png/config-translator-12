"""Tests for variant 12 translator."""
import sys
import json
import subprocess


def run_translator(text, out="out.json"):
    """Run translator with given input and return JSON."""
    res = subprocess.run(
        [sys.executable, "src/main.py", "--output", out],
        input=text,
        text=True,
        capture_output=True
    )
    assert res.returncode == 0, res.stderr
    with open(out, "r", encoding="utf-8") as f:
        return json.load(f)


def test_let():
    """Test variable declaration."""
    data = run_translator("x := 0o10;\n")
    assert data["x"] == 8


def test_dict():
    """Test dictionary parsing."""
    data = run_translator("d := { a => 0o1, b => 0o2 };\n")
    assert data["d"] == {"a": 1, "b": 2}


def test_string():
    """Test string parsing."""
    data = run_translator('s := @"hello";\n')
    assert data["s"] == "hello"


def test_math():
    """Test computation."""
    data = run_translator("a := 0o5;\nb := .[a].;\n")
    assert data["b"] == 5


def test_comment():
    """Test comment preservation."""
    data = run_translator("REM comment\nx := 0o7;\n")
    assert "_comments" in data
    assert data["_comments"][0].startswith("REM")


if __name__ == "__main__":
    test_let()
    test_dict()
    test_string()
    test_math()
    test_comment()
    print("All tests passed!")
