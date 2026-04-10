"""
Tree view of a directory with lines. Use it in the terminal.
Tips: Be cautious of the irrelevant files (such as venv, .venv, .idea, .vs and so on) and large ipynb files.
Requirements: Python>=3.6 without any 3rd party libraries.

Examples:
python tree.py --help
python tree.py .
python tree.py . --display --recursive --suffixes "{'.txt', 'py', '.cpp', '.h'}" --excluded "{'main.exe','inspectionProfiles'}"
python tree.py . -d -r -s "{'.py'}" -e "{'.idea'}"

python tree.py D:/Project/C -dr -s "{'.c', '.h'}" -e "{'.vs', '.idea', 'others', 'bin', 'obj', '.*backup.*'}"
python tree.py D:/Project/C++ -dr -s "{'.h', '.cpp'}" -e "{'.vs', '.idea', 'others', 'bin', 'obj', '.*backup.*', 'cmake-build-debug', 'library'}"
python tree.py D:/Project/Python -dr -s "{'.py'}" -e "{'.idea', 'others', '.*backup.*', '.?venv', 'media', 'data'}"
"""
import argparse
import json
import os
import re
from timeit import timeit
from typing import Dict, Iterable


class Node:
    def __init__(self, name: str):
        self.files: Dict[str, int] = {}
        self.dirs: Dict[str, Node] = {}
        self.name = name
        self.lines = 0


def lines_of_file(path: str) -> int:
    last_error = None
    for encoding in ('utf-8', 'gbk'):
        try:
            with open(path, 'r', encoding=encoding) as infile:
                if path.endswith('.ipynb'):
                    return sum(
                        isinstance(cell['source'], str) or len(cell['source'])
                        for cell in json.load(infile)['cells']
                    )
                return len(infile.readlines())
        except UnicodeDecodeError as e:
            last_error = e
    if last_error is not None:
        raise last_error
    raise UnicodeError(f'Unable to decode file: {path}')


def tree(dir_path: str, *, recursive: bool = True, display: bool = True,
         suffixes: Iterable[str] = None, excluded: Iterable[str] = None) -> str:
    """example: tree_with_lines('.', suffixes={'.py'}, excluded={'.idea', '.?venv'})"""
    total_size = 0  # I don't want to see size anywhere. Only being printed in the end is ok.
    if suffixes is None:
        suffixes = {}
    suffixes = {suffix if suffix[0] == '.' else '.' + suffix for suffix in suffixes if suffix}
    excluded_patterns = [] if excluded is None else [re.compile(p, re.IGNORECASE) for p in excluded]

    def lookup(root: str) -> Node:
        nonlocal total_size
        node = Node(root)
        for item in os.listdir(root):
            if any(pattern.fullmatch(item) for pattern in excluded_patterns):
                continue
            item_path = os.path.join(root, item)
            if os.path.isdir(item_path):
                if recursive:
                    node.dirs[item] = lookup(item_path)
                    node.lines += node.dirs[item].lines
                continue
            if suffixes is None or os.path.splitext(item_path)[1] in suffixes:
                node.files[item] = lines_of_file(item_path)
                node.lines += node.files[item]
                total_size += os.path.getsize(item_path)
        return node

    def show(root: Node, depth: int = 0) -> None:
        for item, subdir in root.dirs.items():
            results.append(f"{' ' * (depth * 4) + item}: {subdir.lines}")
            show(subdir, depth + 1)
        for item, lines in root.files.items():
            results.append(f"{' ' * (depth * 4) + item}: {lines}")

    dir_tree = lookup(dir_path)
    results = []
    if display:
        show(dir_tree)
    results.append(
        f'\nTotal {dir_tree.lines} lines / {total_size / 1024: .3f} kb'
        f' = {dir_tree.lines / total_size * 1024: .3f} lines/kb'
        if dir_tree.lines else f'\nTotal 0 lines'
    )
    return '\n'.join(results)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('root', help='the root directory of the tree view')
    parser.add_argument('-d', '--display', action='store_true',
                        help='whether to display the tree view')
    parser.add_argument('-r', '--recursive', action='store_true',
                        help='whether to traverse the directory recursively')
    parser.add_argument('-s', '--suffixes', type=str, default=None,
                        help='only calculate files with suffix in suffixes')
    parser.add_argument('-e', '--excluded', type=str, default=None,
                        help='excluded files and dirs, represented by full-match regexes')
    args = parser.parse_args()
    print('time:', timeit(lambda: print(tree(
        dir_path=args.root,
        recursive=args.recursive,
        display=args.display,
        suffixes=None if args.suffixes is None else eval(args.suffixes),
        excluded=None if args.excluded is None else eval(args.excluded),
    )), number=1))


if __name__ == '__main__':
    main()
