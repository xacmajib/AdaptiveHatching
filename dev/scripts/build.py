from __future__ import annotations

import logging
import os
import typing
import sys

import lib.fs as fs
import lib.command as command
import lib.bp as bp


class Options(typing.NamedTuple):
    sampleDir: str
    main: str
    clean: bool


# Parsing the command line.
def parse_cli() -> Options:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--main",
        type=str,
        help="The main of the sample.",
        default="main.py",
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Clean the build and dist/executable folder.",
    )
    parser.add_argument("source",
                        nargs='?',
                        help="The sample directory.",
                        type=str,
                        default=".")
    args = parser.parse_args()

    sampleDir = args.source
    if sampleDir == '.':
        sampleDir = os.getcwd()

    return Options(
        sampleDir=args.source,
        main=args.main,
        clean=args.clean,
    )


logger = logging.getLogger("BUILD EXECUTABLE")
logging.basicConfig(level=logging.INFO)


def remove_dir(dir: str):
    fs.remove_dir_p(dir, logger.error)


# Main logic.


def main() -> int:
    options = parse_cli()

    bpId = bp.find_id(options.sampleDir)

    workingDir = os.getcwd()
    if options.clean:
        bp.clean_build_folders(workingDir, bpId.id, logger)

    os.chdir(options.sampleDir)
    os.environ["PYINSTALLER_CONFIG_DIR"] = os.getcwd() #to specify the path to the directory containing PyInstaller configuration files(spec files)
    main = bp.find_main(options.main)

    command.run([
        'poetry', 'update', 'bpsdk12', 'bpsdkbase12', 'bpparameter'
    ], logger)

    additionalHooksDir = '../scripts/hooks'
    command.run([
        'poetry', 'run', 'pyinstaller', '-n', bpId.id,
        '--additional-hooks-dir', additionalHooksDir, main, '--clean',
        '--noconfirm',
        '--distpath', fs.join_path(workingDir, 'dist'),
        '--workpath', fs.join_path(workingDir, 'build'),
    ], logger)

    bpDir = fs.join_path(workingDir, f"dist/{bpId.id}")
    bp.prepare('.', bpDir, bpId.id, logger)
    try:
        bp.verify_models(workingDir, bpDir, logger)
        exit_code = 0
    except Exception:
        exit_code = 1

    os.chdir(workingDir)

    return exit_code

if __name__ == "__main__":
    sys.exit(main())
