from __future__ import annotations

import logging
import os
import sys
import typing
import re

import lib.fs as fs
import lib.command as command
import lib.bp as bp


class Target(typing.NamedTuple):
    platform: str
    directory: str


class Options(typing.NamedTuple):
    sampleDir: str
    main: str
    clean: bool
    build: bool
    additionalTargets: typing.Sequence[Target]
    bin_dir: typing.Optional[str]

# Parsing the command line.
def parse_cli() -> Options:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--main",
        type=str,
        help="The main of the sample (only applicable when --build flag is specified and using non-standard __main__.py).",
        default="",
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Clean the build and dist/executable folder (in the working dir and possibly in the sample dir if --build is specified).",
    )
    parser.add_argument(
        "--build",
        action="store_true",
        help="Builds the Build Processor executable before packaging.",
    )
    parser.add_argument(
        "--bin_dir",
        type=str,
        help="Location of the bin folder",
        default=None)
    parser.add_argument("source",
                        nargs='?',
                        help="The sample directory.",
                        type=str,
                        default=".")
    parser.add_argument(
        "--additional-platforms",
        type=str,
        help="Comma separated list of platforms for the addtional directories (allowed values: linux and win32, as reported by `sys.platform`).",
        default="")
    parser.add_argument(
        "additional",
        nargs="*",
        help="Additional directories with pre-built build processors.")
    args = parser.parse_args()

    sampleDir = args.source
    if sampleDir == '.':
        sampleDir = os.getcwd()

    targets = []
    platforms = args.additional_platforms.split(",") if len(
        args.additional_platforms) > 0 else []
    directories = args.additional if args.additional else []
    if len(platforms) != len(directories):
        raise Exception(
            f"number of specified platforms ({len(platforms)}) does not match the number of additional directories ({len(directories)})"
        )
    for i, platform in enumerate(platforms):
        targets.append(Target(platform=platform, directory=directories[i]))

    return Options(
        sampleDir=args.source,
        main=args.main,
        clean=args.clean,
        build=args.build,
        additionalTargets=targets,
        bin_dir=args.bin_dir,
    )


logger = logging.getLogger("PACK EXECUTABLE")
logging.basicConfig(level=logging.INFO)


def remove_dir(dir: str):
    fs.remove_dir_p(dir, logger.error)

# Look for the doc subfolder
def find_doc(workingDir: str) -> typing.List[bp.DocElement]:
    docDir = fs.join_path(workingDir, "build", "bppack", "doc")
    docList = []

    if os.path.exists(docDir):
        logger.info(f"Found doc dir : {docDir}")
        for file in os.listdir(docDir,):
            docFile = os.path.join(docDir,file)
            if os.path.isfile(docFile):
                if re.match(r"url[0-9]+.txt", file):
                    # We need to read the URL inside url.txt
                    with open(docFile) as fd:
                        #read whole file to a string
                        url = fd.read()
                    content = url.split("\n")
                    if len(content) > 1:
                        logger.info(f"Found URL : {content[0]}") 
                        logger.info(f"Found URL display name : {content[1]}") 
                        docElement = bp.DocElement(content[0], content[1])
                    else:
                        logger.info(f"Found URL : {url}") 
                        docElement = bp.DocElement(url, url)
                    docList.append(docElement)
                else:
                    logger.info(f"Found document : {file}")
                    docElement = bp.DocElement("doc/" + file, os.path.splitext(file)[0])
                    docList.append(docElement)
        return docList
    else:
        return []



def find_bppackager(bin_dir: typing.Optional[str]) -> str:
    dir_name = "BPPackagerForWindows" if sys.platform == "win32" else "BPPackagerForLinux"
    if bin_dir is None:
        packager_dir = fs.walk_parents(fs.dir_name(__file__), "bin", dir_name)
        if packager_dir is None:
            raise Exception("BpPackager not found")
    else:
        packager_dir = os.path.join(bin_dir, dir_name)
    packager_path = os.path.join(packager_dir, "BpPackager.exe" if sys.platform == "win32" else "BpPackager")
    if not os.path.exists(packager_path):
        raise Exception("BpPackager not found", packager_path)
    return packager_path


def create_bp_target(target: str, id: str) -> bp.Target:
    platform = "Windows" if target == "win32" else "Linux"
    dir = "WindowsBinaries" if target == "win32" else "LinuxBinaries"
    executable = bp.executable_path(dir, id)
    return bp.Target(
        platform=platform,
        dir=dir,
        executable=executable,
    )


def find_script(name: str) -> str:
    scriptPath = fs.join_path(fs.dir_name(__file__), name)
    if not os.path.exists(scriptPath):
        raise Exception(
            f"couldn't find script '{name}' (expected it at '{scriptPath}').")
    return scriptPath


def main():
    options = parse_cli()

    bpId = bp.find_id(options.sampleDir)

    workingDir = os.getcwd()
    bpDir = fs.join_path(workingDir, f"dist/{bpId.id}")

    if options.clean:
        bp.clean_build_folders(workingDir, bpId.id, logger)

    # Optionally builds the executable (with build.py, --main flag is forwarded).
    if options.build:
        logger.info("Building executable.")
        buildScriptPath = find_script('build.py')
        cmd = ['python', buildScriptPath]
        if options.clean:
            cmd.append('--clean')
        if len(options.main) > 0:
            cmd.extend(['--main', options.main])
        cmd.append(options.sampleDir)
        command.run(cmd, logger)

    bppackDir = fs.join_path(workingDir, "build", "bppack")
    # Clean the bppack dir by default.
    fs.remove_dir_p(fs.join_path(bppackDir), logger)

    targets = []

    # Copies the optional documentation (in ./doc) to the working folder.
    docDir = fs.join_path(workingDir, "doc")
    additionalDoc = []
    if os.path.exists(docDir):
        logger.info(f"Copying documentation to bppack dir using doc dir: {docDir}.")
        fs.copy_files_in_dir(docDir, fs.join_path(bppackDir, "doc"))
        # Prepares documentation to include in the .bpscpec file
        additionalDoc = find_doc(workingDir)

    # Copies a BP to the working folder (./build).
    def copy_bp_to_build_folder(dir: str, platform: str):
        target = create_bp_target(platform, bpId.id)
        targets.append(target)

        logger.info(
            f"Copying '{target.platform}' build processor to build folder.")
        bppackBinariesDir = fs.join_path(bppackDir, target.dir)
        fs.copy_files_in_dir(dir, bppackBinariesDir)

    # Copies the optionally build or pre-built (in ./dist) Build Processor to the working folder.
    copy_bp_to_build_folder(bpDir, sys.platform)

    # Copies additional Build Processors to the working folder.
    if len(options.additionalTargets) > 0:
        logger.info("Copying additional (pre-built) build processors.")
        for additionalTarget in options.additionalTargets:
            copy_bp_to_build_folder(additionalTarget.directory,
                                    additionalTarget.platform)

    # Creates a .bpspec file (in the ./build folder) for all the Build Processors that were copied above.
    logger.info("Creating .bpspec file (in build folder).")
    bpspecPath = fs.join_path(bppackDir, ".bpspec")
    fs.write_utf8_file(bpspecPath, bp.create_bpspec(bpId, targets, additionalDoc))

    # Creates the .bppack file (in the ./dist folder) starting from the .bpspec file.
    logger.info("Creating .bppack file.")
    bppackager = find_bppackager(options.bin_dir)
    bppackOutputFolder = fs.join_path(workingDir, "dist")
    command.run([bppackager, "pack", "-i", bpspecPath, "-o", bppackOutputFolder],
                logger)


if __name__ == "__main__":
    main()
