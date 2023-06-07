from __future__ import annotations

import os
import sys
import logging

from . import parameters

def setup_logging(output_dir: str):
    root_logger = logging.getLogger()
    fh = logging.FileHandler(os.path.join(output_dir, "processing.log"))
    fh.setLevel(logging.DEBUG)
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    fh.setFormatter(formatter)
    root_logger.addHandler(fh)
    root_logger.setLevel(logging.DEBUG) 

def teardown_logging():
    root_logger = logging.getLogger()
    handlers = root_logger.handlers[:]
    for handler in handlers:
        handler.close()
        root_logger.removeHandler(handler)

def myprint(message: str):
    """
    This function logs the message to the log file and to the standard error.
    In real BPs you would typically only log to the log file.
    """
    log = logging.getLogger(__name__)
    log.info(message)
    print(message, file=sys.stderr)

def process(input_file: str, output_dir: str, job: parameters.Job):
    """
    This function will not do any real processing. Instead, it will log the parameters to the processing.log file.
    """

    setup_logging(output_dir)

    myprint(f"This is a dummy pipeline. No actual processing will happen.")
    myprint(f"Input file '{input_file}'. Output will appear in '{output_dir}'.")
    myprint(f"Platform parameters: {job.platform}")
    myprint(f"Part Default Parameters: {job.part_default}")
    
    teardown_logging()
