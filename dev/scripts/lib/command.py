from __future__ import annotations

import logging
import typing
import sys
import subprocess


def run(args: typing.Sequence[str],
        logger: typing.Optional[logging.Logger] = None):
    if logger:
        logger.info(f"Running command: {args}.")
    use_shell = sys.platform == "win32"
    exit_code = subprocess.call(args, shell=use_shell)
    if exit_code != 0:
        raise Exception(f"exit code of command '{args}' was {exit_code}")
