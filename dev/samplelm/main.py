# This entry point is used for creating an executable in combination with relative imports in __main__.py.

import sys
from samplelm.__main__ import main

# Fix for multiprocessing/concurrent.futures in a PyInstaller app.
from multiprocessing import freeze_support

if __name__ == "__main__":
    freeze_support()

    sys.exit(main())
