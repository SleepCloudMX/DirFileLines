import importlib
import subprocess
import sys


def _import_toml_module():
    for name in ('tomllib', 'tomli'):
        try:
            return importlib.import_module(name)
        except ModuleNotFoundError:
            pass

    try:
        subprocess.run(
            [sys.executable, '-m', 'pip', 'install', 'tomli'],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return importlib.import_module('tomli')
    except Exception:
        return None


tomllib = _import_toml_module()
