"""Тесты интерфейса командной строки."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from confxml.cli import EXIT_ERROR, EXIT_OK, main

ROOT = Path(__file__).resolve().parent.parent


def run_cli(tmp_path, source):
    """Записывает вход, запускает main и возвращает код и путь вывода."""
    src = tmp_path / "in.conf"
    dst = tmp_path / "out.xml"
    src.write_text(source, encoding="utf-8")
    code = main(["-i", str(src), "-o", str(dst)])
    return code, dst


def test_success(tmp_path):
    """Успешная трансляция пишет XML в файл."""
    code, dst = run_cli(tmp_path, "(def a 5);\n'( ?{a} )")
    assert code == EXIT_OK
    assert "<number>5</number>" in dst.read_text(encoding="utf-8")


def test_long_keys(tmp_path):
    """Работают длинные ключи --input и --output."""
    src = tmp_path / "a.conf"
    dst = tmp_path / "a.xml"
    src.write_text("1", encoding="utf-8")
    assert main(["--input", str(src), "--output", str(dst)]) == EXIT_OK
    assert dst.exists()


def test_utf8_comment(tmp_path):
    """Комментарии на русском языке читаются корректно."""
    code, _ = run_cli(tmp_path, "REM Привет, мир\n1")
    assert code == EXIT_OK


def test_syntax_error_reported(tmp_path, capsys):
    """Синтаксическая ошибка: сообщение в stderr, код 1, нет вывода."""
    code, dst = run_cli(tmp_path, "'(1 2")
    assert code == EXIT_ERROR
    assert "Syntax error" in capsys.readouterr().err
    assert not dst.exists()


def test_semantic_error_reported(tmp_path, capsys):
    """Семантическая ошибка сообщается так же."""
    code, _ = run_cli(tmp_path, "?{x}")
    assert code == EXIT_ERROR
    assert "not defined" in capsys.readouterr().err


def test_missing_input_file(tmp_path, capsys):
    """Отсутствующий входной файл даёт сообщение, а не трассировку."""
    dst = tmp_path / "o.xml"
    code = main(["-i", str(tmp_path / "none.conf"), "-o", str(dst)])
    assert code == EXIT_ERROR
    assert "error:" in capsys.readouterr().err


def test_missing_arguments():
    """Без обязательных ключей argparse завершает работу с ошибкой."""
    with pytest.raises(SystemExit):
        main([])


def test_module_entry_point(tmp_path):
    """Запуск через python -m confxml возвращает код завершения."""
    src = tmp_path / "in.conf"
    dst = tmp_path / "out.xml"
    src.write_text("'(1 2)", encoding="utf-8")
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    result = subprocess.run(
        [sys.executable, "-m", "confxml", "-i", str(src), "-o", str(dst)],
        env=env, check=False)
    assert result.returncode == EXIT_OK
    assert dst.exists()