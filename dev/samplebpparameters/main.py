# This entry point is used for creating an executable in combination with relative imports in __main__.py.

import sys
from samplebpparameters.__main__ import main

if __name__ == "__main__":
    sys.exit(main())
