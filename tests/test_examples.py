"""Тесты трёх примеров конфигураций из разных предметных областей."""

from pathlib import Path

import pytest

from confxml.cli import EXIT_OK, main

ROOT = Path(__file__).resolve().parent.parent
NAMES = ["network", "graphics", "school"]


@pytest.mark.parametrize("name", NAMES)
def test_example_matches_expected(name, tmp_path):
    """Результат трансляции примера совпадает с эталонным XML."""
    dst = tmp_path / f"{name}.xml"
    code = main(["-i", str(ROOT / "examples" / f"{name}.conf"),
                 "-o", str(dst)])
    expected = (ROOT / "tests" / "expected" / f"{name}.xml").read_text(
        encoding="utf-8")
    assert code == EXIT_OK
    assert dst.read_text(encoding="utf-8") == expected