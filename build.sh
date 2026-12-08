#! /bin/bash

uv run pyinstaller pac-man.py --add-data "font:font" --add-data "sprite:sprite" --add-data "config.json:." --onefile