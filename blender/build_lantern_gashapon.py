"""Compatibility entry point. Rebuilds Lantern from the current reference."""
import os
import runpy

script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_lantern_reference.py")
runpy.run_path(script, run_name="__main__")
