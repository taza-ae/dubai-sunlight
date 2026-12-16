"""CI check: the page's copy of the library is the library, and the tables rebuild byte for byte.
Run: python tools/check_build.py"""
import filecmp, os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ok = True
if not filecmp.cmp(os.path.join(ROOT, "js", "src", "index.js"), os.path.join(ROOT, "docs", "sunlight.js"), shallow=False):
    print("docs/sunlight.js differs from js/src/index.js: run  cp js/src/index.js docs/sunlight.js"); ok = False
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "make_data.py")], check=True, env={**os.environ, "DATA_DIR": tmp},
                   stdout=subprocess.DEVNULL)
    for f in sorted(os.listdir(tmp)):
        same = filecmp.cmp(os.path.join(tmp, f), os.path.join(ROOT, "data", f), shallow=False)
        print(("same     " if same else "DIFFERS  ") + "data/" + f)
        ok &= same
sys.exit(0 if ok else 1)
