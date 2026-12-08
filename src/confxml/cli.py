"""Интерфейс командной строки."""

import argparse
import sys

from confxml.errors import ConfigError
from confxml.parser import translate
from confxml.xmlout import to_xml

EXIT_OK = 0
EXIT_ERROR = 1


def build_parser():
    """Создаёт разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="confxml",
        description="Преобразует учебный конфигурационный язык в XML.",
    )
    parser.add_argument(
        "-i", "--input", required=True, help="путь к входному файлу"
    )
    parser.add_argument(
        "-o", "--output", required=True, help="путь к выходному XML-файлу"
    )
    return parser


def convert(input_path, output_path):
    """Читает входной файл, транслирует его и пишет XML в выходной."""
    with open(input_path, encoding="utf-8") as source:
        text = source.read()
    xml_text = to_xml(translate(text))
    with open(output_path, "w", encoding="utf-8") as target:
        target.write(xml_text)


def main(argv=None):
    """Точка входа: возвращает код завершения процесса."""
    args = build_parser().parse_args(argv)
    try:
        convert(args.input, args.output)
    except (ConfigError, OSError, UnicodeDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK