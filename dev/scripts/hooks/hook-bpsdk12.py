import PyInstaller.log as logging
from PyInstaller import compat
from PyInstaller.utils import hooks

dll_dir = compat.base_prefix + "/Lib/site-packages/bpsdk12/extensions"
logger = logging.getLogger(__name__)
logger.info("Gathering dynamic libraries of bpsdk12")
binaries = hooks.collect_dynamic_libs("bpsdk12")
assert (len(binaries) > 0)
