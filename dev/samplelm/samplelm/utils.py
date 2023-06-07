from __future__ import annotations
import typing
from collections import defaultdict

T = typing.TypeVar('T')
U = typing.TypeVar('U')

def partition_by_key(iterable: typing.Iterable[T], f: typing.Callable[[T], U]) -> typing.Mapping[U, typing.List[T]]:
    result = defaultdict(list)
    for item in iterable:
        result[f(item)].append(item)
    return result

def _identity(a: T) -> T:
    return a

def unique_filter(iterable: typing.Iterable[T], f: typing.Callable[[T], object] = _identity) -> typing.Iterable[T]:
    cache: typing.Set[object] = set()
    for item in iterable:
        key = f(item)
        if key not in cache:
            cache.add(key)
            yield item

def human_file_size(size: int) -> str:
    if size <= 0:
        return "0"
    if size <= 1024 * 4:
        return f"{size} B"
    if size <= 1024 * 1024 * 4:
        return f"{size / 1024.0:.2f} KiB"
    if size <= 1024 * 1024 * 1024 * 4:
        return f"{size / (1024.0 * 1024.0):.2f} MiB"
    if size <= 1024 * 1024 * 1024 * 1024 * 4:
        return f"{size / (1024.0 * 1024.0 * 1024.0):.2f} GiB"
    else:
        return f"{size / (1024.0 * 1024.0 * 1024.0 * 1024.0):.2f} TiB"
