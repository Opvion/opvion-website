#!/usr/bin/env python3
"""Swap the app's inline Opvion mark for the new dotted symbol in a built bundle.

Usage: patch-logo.py <dir containing index.html and assets/>
The app draws its mark as an inline <svg> (aria-label "Opvion"); that component
is minified, so match it structurally. Dot colours follow the `.dark` class the
app's ThemeContext toggles on <html>. Fails loudly if the mark isn't found.
The bundle is then renamed to its new content hash and index.html repointed:
_headers serves /demo/assets/* as immutable, so changed bytes need a new URL.
"""
import base64, glob, hashlib, os, re, sys

DOTS = [  # cx, cy, r, light fill, dark fill (from the logo's colour-light/dark SVGs)
    (23.76, 66.58, 1.87, "#d3d6dd", "#2b2f3d"), (17.02, 60.84, 2.31, "#d2cac1", "#484444"),
    (12.19, 51.06, 2.86, "#d0bea5", "#655a4a"), (12.77, 37.65, 3.53, "#cfb289", "#826f51"),
    (22.90, 24.69, 4.36, "#cda66e", "#9e8457"), (42.80, 21.86, 5.38, "#cc9a52", "#bb995e"),
    (59.75, 39.47, 6.65, "#ca8e36", "#d8af64"), (48.24, 66.58, 8.21, "#c9821a", "#f5c46b"),
]
css = "".join(f".od{i}{{fill:{l}}}.dark .od{i}{{fill:{d}}}" for i, (_, _, _, l, d) in enumerate(DOTS))

root = sys.argv[1]
(path,) = glob.glob(os.path.join(root, "assets", "index-*.js"))
src = open(path, encoding="utf-8").read()
pat = re.compile(r'function (\w+)\(\{size:(\w+)=24,className:(\w+)\}\)\{return (\w+)\.jsxs\("svg",\{viewBox:"0 0 24 24".{0,600}?"aria-label":"Opvion",children:\[.*?\]\}\)\}')
m = pat.search(src)
if not m:
    sys.exit("✗ app logo component not found — did upstream change?")
name, size, cls, jsx = m.groups()
dots = ",".join(f'{jsx}.jsx("circle",{{className:"od{i}",cx:"{x}",cy:"{y}",r:"{r}"}})' for i, (x, y, r, _, _) in enumerate(DOTS))
new = (f'function {name}({{size:{size}=24,className:{cls}}}){{return {jsx}.jsxs("svg",{{viewBox:"7.35 15.15 61 61",'
       f'width:{size},height:{size},className:{cls},role:"img","aria-label":"Opvion",children:[{jsx}.jsx("style",{{children:"{css}"}}),{dots}]}})}}')
out = src[:m.start()] + new + src[m.end():]
digest = base64.urlsafe_b64encode(hashlib.sha256(out.encode()).digest()).decode()[:8]
new_path = os.path.join(root, "assets", f"index-{digest}.js")
open(new_path, "w", encoding="utf-8").write(out)
if new_path != path:
    os.remove(path)
page = os.path.join(root, "index.html")
html = open(page, encoding="utf-8").read()
old_name = os.path.basename(path)
if old_name not in html:
    sys.exit("✗ bundle not referenced from index.html")
open(page, "w", encoding="utf-8").write(html.replace(old_name, os.path.basename(new_path)))
print("  patched logo ->", new_path)
