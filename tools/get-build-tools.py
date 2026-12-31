#!/usr/bin/env python3
"""Gets the build tools into carplay-core/ihu. They are aaayd's, from SPAppstore, under PolyForm Noncommercial 1.0.0, so they are not part of this
GPL repository. They come unchanged from CarPlay Core, at the commit this app was made on.

  python tools/get-build-tools.py                 with git, from GitHub
  python tools/get-build-tools.py FOLDER          from a clone of CarPlay Core that you already have

By using them you accept their licence, carplay-core/ihu/LICENSE.md: any noncommercial use, no selling."""
import os, shutil, subprocess, sys, tempfile

REPO, COMMIT = "https://github.com/nis057489/Sensus-CarPlay-Core", "3af7ee71da7107512d27d4cacdf362418efec1b7"
WANTED = ["ihu/LICENSE.md", "ihu/applog.h", "ihu/divide.s", "ihu/libc/stdlib.h", "ihu/libc/string.h", "ihu/manifest.py", "ihu/toolchain.py", "ihu/vbf.py"]
TO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "carplay-core")


def git(folder, *what): return subprocess.run(["git", "-C", folder, *what], check=True, stdout=subprocess.PIPE).stdout


def main():
    if not shutil.which("git"): sys.exit("git is missing: https://git-scm.com")
    with tempfile.TemporaryDirectory() as made:
        folder = sys.argv[1] if len(sys.argv) > 1 else made
        if folder == made: git(made, "init", "-q"); git(made, "fetch", "-q", "--depth", "1", REPO, COMMIT)
        for name in WANTED:                                       # by the commit's own hash, so nobody can hand over other files
            data = git(folder, "show", COMMIT + ":" + name); target = os.path.join(TO, *name.split("/"))
            os.makedirs(os.path.dirname(target), exist_ok=True); open(target, "wb").write(data)
    print("%d files in %s. Their licence: ihu/LICENSE.md, PolyForm Noncommercial 1.0.0" % (len(WANTED), os.path.join(TO, "ihu")))


if __name__ == "__main__": main()
