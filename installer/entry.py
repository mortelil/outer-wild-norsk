# SPDX-License-Identifier: GPL-3.0-only
import sys
import gui
from outer import OuterInstaller
gui.Installer = OuterInstaller
if __name__ == '__main__':
    sys.exit(gui.main())
