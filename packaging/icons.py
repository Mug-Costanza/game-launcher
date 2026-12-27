#!/usr/bin/env python3
"""Makes icons for Windows (.ico) and Mac (.icns) from an .svg:  icons.py picture.svg out.ico|out.icns"""
import io, sys, gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf
from PIL import Image
def at(n): return Image.open(io.BytesIO(GdkPixbuf.Pixbuf.new_from_file_at_size(sys.argv[1], n, n).save_to_bufferv("png", [], [])[1])).convert("RGBA")
sizes = (16, 32, 48, 64, 128, 256) if sys.argv[2].endswith(".ico") else (32, 64, 128, 256, 512, 1024); pics = [at(n) for n in sizes]
if sys.argv[2].endswith(".ico"): pics[-1].save(sys.argv[2], sizes=[(n, n) for n in sizes], append_images=pics[:-1])
else: pics[-1].save(sys.argv[2], append_images=pics[:-1])
