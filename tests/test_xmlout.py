"""Тесты построения XML."""

import xml.etree.ElementTree as ET

from confxml.xmlout import to_xml


def test_empty_config():
    """Пустой список значений даёт пустой корень."""
    root = ET.fromstring(to_xml([]))
    assert root.tag == "config"
    assert len(root) == 0


def test_number_element():
    """Число превращается в <number>."""
    root = ET.fromstring(to_xml([42]))
    assert [(e.tag, e.text) for e in root] == [("number", "42")]


def test_nested_arrays():
    """Вложенные массивы превращаются во вложенные <array>."""
    root = ET.fromstring(to_xml([[1, [2]]]))
    outer = root[0]
    assert outer.tag == "array"
    assert outer[0].text == "1"
    assert outer[1][0].text == "2"


def test_declaration_and_indent():
    """Документ начинается с XML-декларации и имеет отступы."""
    text = to_xml([[1]])
    assert text.startswith('<?xml version="1.0" encoding="UTF-8"?>\n')
    assert "\n  <array>\n    <number>1</number>\n" in text