import PyInstaller.log as logging
from PyInstaller import compat
from PyInstaller.utils import hooks

dll_dir = compat.base_prefix + "/Lib/site-packages/bpsdkbase12/extensions"
logger = logging.getLogger(__name__)
logger.info("Gathering dynamic libraries of bpsdkbase12")
binaries = hooks.collect_dynamic_libs("bpsdkbase12")
assert (len(binaries) > 0)
