#!/usr/bin/env python3
"""
Вариант №21
Инструмент командной строки для преобразования учебного конфигурационного языка в JSON.

Использование: python config_to_json.py <путь_к_файлу>

Синтаксис языка:
- Комментарии: { ... }
- Числа: 123 или 0xFF
- Строки: "текст"
- Словари: begin имя := значение; end
- Константы: (def имя значение) и $имя$

Используется библиотека Lark для синтаксического разбора.
Установка: pip install lark
"""

import json
import sys
from typing import Any, Dict

from lark import Lark, Transformer, v_args
from lark.exceptions import LarkError, UnexpectedInput


# Грамматика учебного конфигурационного языка в формате Lark (EBNF)
GRAMMAR = r"""
    start: definition* value

    definition: "(" "def" NAME value ")"

    ?value: number
          | string
          | dict
          | const_ref

    dict: "begin" assignment* "end"
    assignment: NAME ":=" value ";"

    const_ref: "$" NAME "$"

    number: DEC_NUMBER | HEX_NUMBER
    string: ESCAPED_STRING

    DEC_NUMBER: /[0-9]+/
    HEX_NUMBER: /0[xX][0-9a-fA-F]+/
    NAME: /[a-zA-Z][a-zA-Z0-9_]*/
    ESCAPED_STRING: "\"" /([^"\\]|\\.)*/ "\""
    COMMENT: "{" /[^}]*/ "}"

    %import common.WS
    %ignore WS
    %ignore COMMENT
"""


class ConfigTransformer(Transformer):
    """Трансформер для преобразования дерева разбора в Python-объекты."""
    
    def __init__(self):
        super().__init__()
        self.constants: Dict[str, Any] = {}
    
    def start(self, items):
        return items[-1]
    
    def definition(self, items):
        name, value = items
        self.constants[str(name)] = value
        return None
    
    @v_args(inline=True)
    def dict(self, *assignments):
        result = {}
        for assignment in assignments:
            if assignment is not None:
                name, value = assignment
                result[name] = value
        return result
    
    def assignment(self, items):
        name, value = items
        return (str(name), value)
    
    def const_ref(self, items):
        name = str(items[0])
        if name not in self.constants:
            raise ValueError(f"Константа '{name}' не определена")
        return self.constants[name]
    
    def number(self, items):
        token = items[0]
        value = str(token)
        if value.lower().startswith('0x'):
            return int(value, 16)
        return int(value)
    
    def string(self, items):
        token = items[0]
        content = str(token)[1:-1]
        # Обрабатываем escape-последовательности
        result = []
        i = 0
        while i < len(content):
            if content[i] == '\\' and i + 1 < len(content):
                next_char = content[i + 1]
                if next_char == 'n':
                    result.append('\n')
                elif next_char == 't':
                    result.append('\t')
                elif next_char == '"':
                    result.append('"')
                elif next_char == '\\':
                    result.append('\\')
                else:
                    result.append(next_char)
                i += 2
            else:
                result.append(content[i])
                i += 1
        return ''.join(result)


# Создаём парсер Lark с LALR-алгоритмом
parser = Lark(GRAMMAR, start='start', parser='lalr')


def parse(text: str) -> Any:
    """Парсит текст конфигурации и возвращает результат."""
    tree = parser.parse(text)
    transformer = ConfigTransformer()
    return transformer.transform(tree)


def format_error(e: UnexpectedInput, text: str) -> str:
    """Форматирует ошибку парсинга с указанием позиции."""
    lines = text.split('\n')
    line_num = e.line
    col_num = e.column
    
    msg = f"Синтаксическая ошибка в строке {line_num}, позиция {col_num}"
    
    if 1 <= line_num <= len(lines):
        msg += f"\n  {lines[line_num - 1]}"
        msg += f"\n  {' ' * (col_num - 1)}^"
    
    if hasattr(e, 'expected') and e.expected:
        expected = ', '.join(sorted(e.expected))
        msg += f"\nОжидалось: {expected}"
    
    return msg


def main():
    if len(sys.argv) < 2:
        print("Использование: python config_to_json.py <файл>", file=sys.stderr)
        print("\nПример: python config_to_json.py input.conf", file=sys.stderr)
        sys.exit(1)
    
    filepath = sys.argv[1]
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Ошибка: файл не найден: {filepath}", file=sys.stderr)
        sys.exit(1)
    except IOError as e:
        print(f"Ошибка чтения файла: {e}", file=sys.stderr)
        sys.exit(1)
    
    try:
        result = parse(content)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except UnexpectedInput as e:
        print(f"Ошибка: {format_error(e, content)}", file=sys.stderr)
        sys.exit(1)
    except LarkError as e:
        print(f"Ошибка парсинга: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
