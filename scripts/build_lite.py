"""Build the Ternwater notebook and its browser-local Python runtime in _site/."""

import json
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

from jupyter_core.paths import jupyter_path
from runtime_notices import PYODIDE_VERSION, collect_runtime_notices, download


ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "_build"
PROJECT = BUILD / "lite"
SITE = ROOT / "_site"
CORE_ARCHIVE = f"pyodide-core-{PYODIDE_VERSION}.tar.bz2"
RELEASE = f"https://github.com/pyodide/pyodide/releases/download/{PYODIDE_VERSION}"
WHEELS = f"https://cdn.jsdelivr.net/pyodide/v{PYODIDE_VERSION}/full"
COMM = "comm-0.2.3-py3-none-any.whl"
CONTENT = (
    "notebooks/ternwater.ipynb",
    "notebooks/cartography.py",
    "notebooks/cartography_data.py",
    "notebooks/cartography_render.py",
    "notebooks/samples.csv",
    "notebooks/ColorBrewer-LICENSE.txt",
    "integrations/rustgis/catchments.geojson",
)


def prepare_runtime():
    runtime = PROJECT / "static" / "pyodide"
    runtime.mkdir(parents=True, exist_ok=True)
    archive = BUILD / "downloads" / CORE_ARCHIVE
    download(f"{RELEASE}/{CORE_ARCHIVE}", archive,
             "1016c31e39ce3764d9a418cbb491a392c802c1b86ccc1367f009f5c59bf8f5fd")
    with tarfile.open(archive) as bundle:
        for name in ("pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm",
                     "python_stdlib.zip", "pyodide-lock.json"):
            with bundle.extractfile(f"pyodide/{name}") as source:
                (runtime / name).write_bytes(source.read())

    # These packages start the pinned JupyterLite kernel. Resolve their full
    # dependency trees against the lockfile that shipped with this interpreter.
    packages = json.loads((runtime / "pyodide-lock.json").read_bytes())["packages"]
    pending = ["micropip", "ipython", "jedi"]
    fetched = set()
    while pending:
        name = pending.pop().lower().replace("_", "-")
        if name in fetched:
            continue
        pkg = packages[name]
        wheel = pkg["file_name"]
        download(f"{WHEELS}/{wheel}", runtime / wheel, pkg["sha256"])
        fetched.add(name)
        pending.extend(pkg["depends"])

    # The kernel also needs comm, distributed through PyPI.
    download("https://files.pythonhosted.org/packages/60/97/"
             f"891a0971e1e4a8c5d2b20bbe0e524dc04548d2307fee33cdeba148fd4fc7/{COMM}",
             PROJECT / "pypi" / COMM,
             "c615d91d75f7f04f095b30d1c1711babd43bdc6419c1be9886a85f2f4e489417")


def main():
    contents = PROJECT / "files"
    contents.mkdir(parents=True, exist_ok=True)
    for name in CONTENT:
        shutil.copyfile(ROOT / name, contents / Path(name).name)
    prepare_runtime()

    extension = next(
        Path(folder) / "@jupyterlite" / "pyodide-kernel-extension"
        for folder in jupyter_path("labextensions")
        if (Path(folder) / "@jupyterlite/pyodide-kernel-extension/package.json").is_file()
    )
    config = {"jupyter-config-data": {"litePluginSettings": {
        "@jupyterlite/pyodide-kernel-extension:kernel": {"disablePyPIFallback": True}
    }}}
    (PROJECT / "jupyter-lite.json").write_text(json.dumps(config), encoding="utf-8")
    subprocess.run([
        sys.executable, "-m", "jupyter", "lite", "build",
        "--lite-dir", str(PROJECT), "--output-dir", str(SITE), "--apps=lab",
        "--LiteBuildConfig.ignore_sys_prefix=True",
        f"--LiteBuildConfig.federated_extensions={extension}",
        "--disable-addons=jupyterlite-xeus", "--no-sourcemaps",
    ], cwd=PROJECT, check=True)
    (SITE / "index.html").write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        '<title>Ternwater cartography notebook</title>'
        '<script id="jupyter-config-data" type="application/json" '
        'data-jupyter-lite-root=".">{}</script>'
        '<meta http-equiv="refresh" content="0;url=lab/index.html?path=ternwater.ipynb">'
        '<a href="lab/index.html?path=ternwater.ipynb">Open the Ternwater notebook</a>'
        '</html>\n', encoding="utf-8",
    )
    collect_runtime_notices(SITE / "licenses")
    (SITE / ".nojekyll").touch()


if __name__ == "__main__":
    main()
