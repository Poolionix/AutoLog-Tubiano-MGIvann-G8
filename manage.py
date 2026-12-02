#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def _patch_context_copy():
    try:
        from django.template.context import BaseContext, Context

        def _safe_copy(self):
            cls = self.__class__
            duplicate = cls.__new__(cls)
            if hasattr(self, "__dict__"):
                duplicate.__dict__.update(self.__dict__)
            duplicate.dicts = self.dicts[:]
            return duplicate

        BaseContext.__copy__ = _safe_copy
        Context.__copy__ = _safe_copy
    except Exception:
        pass


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'autolog_project.settings')
    _patch_context_copy()
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()