import os
import sys

from cx_Freeze import Executable, setup

root = os.path.dirname(os.path.abspath(__file__))
main_script = os.path.join(root, "main.py")

all_forder = ["classPack", "Assets", "src"]

base = "Win32GUI" if sys.platform == "win32" else None

include_files = []
for folder in all_forder:
    folder_path = os.path.join(root, folder)
    if os.path.exists(folder_path):
        include_files.append((folder_path, folder))

executables = [Executable(main_script, base=base, target_name="Asteroids X")]

setup(
    name="Asteroids X",
    version="1.0",
    description="Asteroids X application",
    options={
        "build_exe": {
            "packages": ["pygame", "os", "sqlite3", "asteroids"],
            "include_files": include_files,
            "path": sys.path + [os.path.join(root, "src")],
        }
    },
    executables=executables,
)
