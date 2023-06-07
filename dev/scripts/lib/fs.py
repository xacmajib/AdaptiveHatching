from __future__ import annotations

import glob
import os
import shutil
import stat
import typing


def copy_file(sourcePath: str, destinationDir: str, name: str = ""):
    """ Copies the specified file at sourcePath to the directory destinationDir. Set name if you want the copied file to have a different name. """
    if not os.path.exists(destinationDir):
        os.makedirs(destinationDir, exist_ok=True)

    destinationPath = destinationDir if len(name) == 0 else join_path(
        destinationDir, name)
    shutil.copy(sourcePath, destinationPath)


def copy_files_in_dir(sourceDir: str,
                      destinationDir: str,
                      exclude: typing.Sequence[str] = []):
    sourceDir = os.path.normpath(sourceDir)
    destinationDir = os.path.normpath(destinationDir)

    for name in os.listdir(sourceDir):
        path = os.path.join(sourceDir, name)
        if is_file_excluded(path, exclude):
            continue

        if os.path.isfile(path) or os.path.islink(path):
            copy_file(path, destinationDir)
        elif os.path.isdir(path):
            copy_files_in_dir(path, os.path.join(destinationDir, name),
                              exclude)


def dir_name(file: str) -> str:
    return os.path.dirname(os.path.abspath(file))


def find_single_file(pattern: str) -> str:
    matches = glob.glob(pattern)
    matches = list(filter(lambda path: os.path.isfile(path), matches))
    if len(matches) == 0:
        raise Exception(f"no file matching the pattern {pattern}")
    if len(matches) > 1:
        raise Exception(f"more than one file matching the pattern {pattern}")
    return matches[0]


def walk_parents(cwd: str, *paths: str, debug: bool = False) -> typing.Optional[str]:
    while True:
        found = os.path.join(cwd, *paths)
        if os.path.exists(found):
            print(f"walk_parents(): {repr(found)} exists!")
            return found
        print(f"walk_parents(): {repr(found)} does not exist")
        parent_dir = os.path.dirname(cwd)
        if parent_dir == cwd:
            break
        cwd = parent_dir
    return None


def is_file_excluded(file: str, exclude: typing.Sequence[str] = []) -> bool:
    if not exclude:
        return False
    for exclusion in exclude:
        if exclusion in file:
            return True
    return False


def join_path(path: str, *paths: str) -> str:
    return os.path.normpath(os.path.join(path, *paths))


def read_utf8_file(path: str) -> str:
    with open(path, encoding='utf8') as file:
        return file.read()


def read_utf8_file_lines(path: str) -> list[str]:
    with open(path, encoding='utf8') as file:
        return file.readlines()


def read_binary_file(path: str) -> bytes:
    with open(path, mode='rb') as file:
        return file.read()


def remove_dir(path: str) -> typing.Sequence[str]:
    if not os.path.exists(path):
        return []
    failed = remove_dir_content(path)
    os.rmdir(path)
    return failed


def remove_dir_p(path: str, print):
    failed = remove_dir(path)
    for path in failed:
        print(f"failed to delete {path}")


def remove_dir_content(root: str):
    failed = []
    for name in os.listdir(root):
        path = os.path.join(root, name)
        try:
            if os.path.isfile(path) or os.path.islink(path):
                remove_file(path)
            elif os.path.isdir(path):
                failed_dir = remove_dir(path)
                failed.extend(failed_dir)
        except Exception:
            failed.append(path)
    return failed


def remove_dir_content_p(root: str, print):
    failed = remove_dir_content(root)
    for path in failed:
        print(f"failed to delete {path}")


def remove_file(path: str):
    try:
        os.unlink(path)
    except Exception:
        # Assume it is a read-only file, so make it writable & try again.
        os.chmod(path, stat.S_IWRITE)
        os.unlink(path)


def write_utf8_file(path: str, content: str):
    with open(path, 'w', encoding='utf8') as file:
        file.write(content)
