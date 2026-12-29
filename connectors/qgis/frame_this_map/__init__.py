# SPDX-License-Identifier: GPL-2.0-or-later
"""QGIS entry point."""
def classFactory(iface):
    from .plugin import FrameThisMap
    return FrameThisMap(iface)
