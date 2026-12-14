#!/usr/bin/env -S just --justfile

set default-list := true

version := `python -c "from i2cc import __version__; print(__version__)"`

mkdocs:
    mkdocs build & sleep 1 & mkdocs gh-deploy

make-linux-app-image:
    nuitka src/i2cc/main.py --enable-plugin=pyside6 --linux-create-installer --product-name=i2cc --product-version=1 --company-name=BrainlessSoftware --mode=app-dist --include-package-data=rgscore --include-data-files='src/i2cc/images/*.png=i2cc/images/' --linux-app-console-mode=disable --linux-app-icon=src/i2cc/images/i2cc-logo.png --linux-installer-output="i2cc-{{version}}-linux-x86_64.AppImage" --remove-output
