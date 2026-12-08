"""Построение XML-документа из вычисленных значений."""

import xml.etree.ElementTree as ET

DECLARATION = '<?xml version="1.0" encoding="UTF-8"?>\n'


def to_element(value):
    """Преобразует число или массив (с вложенностью) в XML-элемент."""
    if isinstance(value, list):
        element = ET.Element("array")
        element.extend(to_element(item) for item in value)
        return element
    element = ET.Element("number")
    element.text = str(value)
    return element


def to_xml(values):
    """Возвращает текст XML-документа с корнем <config>."""
    root = ET.Element("config")
    root.extend(to_element(value) for value in values)
    ET.indent(root, space="  ")
    return DECLARATION + ET.tostring(root, encoding="unicode") + "\n"