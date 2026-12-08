#!/usr/bin/env -S just --justfile

set default-list := true

mkdocs:
    mkdocs build & sleep 1 & mkdocs gh-deploy

make-linux-app-image:
    nuitka src/i2cc/main.py --enable-plugin=pyside6 --linux-create-installer
    --product-name=i2cc --product-version=1 --company-name=BrainlessSoftware
    --mode=app-dist --include-data-files='src/i2cc/images/*.png=images/'
    --linux-app-console-mode=disable
    --linux-app-icon=src/i2cc/images/i2cc-logo.png
    --linux-installer-output=i2cc.AppImage --remove-output
