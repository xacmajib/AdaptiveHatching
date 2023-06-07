from __future__ import annotations

from . import command
from . import fs

import logging
import os
import re
import sys
import typing


class Target(typing.NamedTuple):
    platform: str
    dir: str
    executable: str


class DocElement(typing.NamedTuple):
    path: str
    displayName: str

class ID(typing.NamedTuple):
    id: str
    name: str
    version: str

    @staticmethod
    def create(id: str) -> ID:
        m = re.match(r'BP_(\w+)_([\d\.]+)', id)
        if m:
            return ID(
                id=id,
                name=m.group(1),
                version=m.group(2),
            )
        raise Exception(f"invalid ID '{id}'")

    @staticmethod
    def create_from_id_txt(path: str) -> ID:
        id = fs.read_utf8_file(path)
        return ID.create(id.strip())


def clean_build_folders(sampleDir: str, bpId: str, logger: logging.Logger):
    logger.info(f"Cleaning build and dist/{bpId} folder.")
    fs.remove_dir_p(fs.join_path(sampleDir, 'build'), logger)
    bpDir = fs.join_path(sampleDir, f"dist/{bpId}")
    fs.remove_dir_p(bpDir, logger)


def create_bpspec(id: ID, folders: typing.Sequence[Target], docs: typing.List[DocElement]) -> str:
    def loop(template: str, tag: str, substitute,
             values: typing.Sequence[typing.Any]) -> str:
        start = template.find("{{#" + tag + "}}")
        end = template.find("{{/" + tag + "}}", start)
        value_template = template[start + len(tag) + 5:end]
        substituted = template[:start]
        for value in values:
            substituted += substitute(value_template, value)
        substituted += template[end + len(tag) + 5:]
        return substituted

    def substitute(template: str, tag: str, value: str) -> str:
        return template.replace("{{" + tag + "}}", value)

    def substitute_binaries(template: str, folder: Target) -> str:
        template = substitute(template, 'platform', folder.platform)
        template = substitute(template, 'dir', folder.dir)
        return template

    def substitute_files(template: str, folder: Target) -> str:
        template = substitute(template, 'executable', folder.executable)
        template = substitute(template, 'dir', folder.dir)
        return template
    
    def substitute_documentations(template: str, doc: DocElement) -> str:
        template = substitute(template, 'doc_url', doc.path)
        template = substitute(template, 'doc_name', doc.displayName)
        return template
    
    def substitute_files_docs(template: str, doc: DocElement) -> str:
        return template

    templatePath = fs.join_path(fs.dir_name(__file__), "bpspec.template")
    template = fs.read_utf8_file(templatePath)
    substituted = template
    substituted = substitute(substituted, 'name', id.name)
    substituted = substitute(substituted, 'version', id.version)
    substituted = loop(substituted, 'binaries', substitute_binaries, folders)
    substituted = loop(substituted, 'documentations', substitute_documentations, docs)
    substituted = loop(substituted, 'files', substitute_files, folders)
    substituted = loop(substituted, 'files_doc', substitute_files_docs, [] if len(docs) == 0 else [docs[0]])
    return substituted


def executable_path(dir: str, id: str) -> str:
    executableName = f"{id}.exe" if sys.platform == "win32" else id
    return fs.join_path(dir, executableName)


def find_id(sourceDir: str) -> ID:
    bpPlatformIdPath = fs.find_single_file(fs.join_path(sourceDir, "*/BP.txt"))
    return ID.create_from_id_txt(bpPlatformIdPath)


def find_main(main: str = "main.py") -> str:
    main = os.path.normpath(main)
    if os.path.exists(main):
        return main
    return fs.find_single_file("*/__main__.py")


def generate_models(executablePath: str, outputDir: str,
                    logger: logging.Logger, imageDir: str):
    logger.info("Generating build processor models.")
    logger.info(f" - Using: {executablePath}.")
    logger.info(f" - Output directory: {outputDir}.")
    command.run([executablePath, "generate-models", outputDir, "--images-dir", imageDir])


def prepare(sourceDir: str, binariesDir: str, id: str, logger: logging.Logger):
    imageDir = fs.join_path(sourceDir, "../images")
    logger.info(f"Using images dir: {imageDir}.")
    logger.info("Copying images to binaries directory.")
    fs.copy_files_in_dir(imageDir, fs.join_path(binariesDir, "Images"))
    executablePath = executable_path(binariesDir, id)
    generate_models(executablePath, binariesDir, logger, imageDir)


def verify_models(cwd: str, output_dir: str, logger: logging.Logger):
    if sys.platform == "win32":
        parameter_tool = fs.walk_parents(cwd, "bin", "ParameterModelToolForWindows", "ParameterModelTool.exe")
    elif sys.platform == "linux":
        parameter_tool = fs.walk_parents(cwd, "bin", "ParameterModelToolForLinux", "ParameterModelTool")
    else:
        parameter_tool = None

    if parameter_tool is None:
        logger.warn("Unable to find ParameterModelTool, skipping...")
        return

    command.run([parameter_tool, "verify", output_dir])

def write_proxy_config(configPath: str, workingDir: str, module: str):
    with open(configPath, 'w+', encoding='utf8') as file:
        file.write(
            f'program={sys.executable}\ncurrent_dir={workingDir}\narg=-m\narg={module}\n')
