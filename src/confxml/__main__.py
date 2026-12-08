"""Запуск: python -m confxml -i input.conf -o output.xml."""

import sys

from confxml.cli import main

if __name__ == "__main__":
    sys.exit(main())