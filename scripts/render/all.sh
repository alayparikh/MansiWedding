#!/bin/zsh
# Render every picture into public/art. Needs a Python with bpy, numpy, scipy and pillow; pass it as PYTHON.
set -e
cd "${0:A:h}"
for f in sketch jewels drapery envelope card; do "${PYTHON:-python3}" $f.py; done
ART_SAMPLES=48 "${PYTHON:-python3}" bow.py
