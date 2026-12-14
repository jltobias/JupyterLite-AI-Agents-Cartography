"""Collect upstream notices for the four browser runtime distributions."""

import hashlib
from importlib.metadata import distribution
from pathlib import Path
import shutil
from tempfile import NamedTemporaryFile
from urllib.request import urlopen


PYODIDE_VERSION = "314.0.6"
CPYTHON_VERSION = "3.14.2"  # info.python in this Pyodide release's pyodide-lock.json.
CACHE = Path(__file__).resolve().parents[1] / "_build" / "downloads" / "notices"
REMOTE_NOTICES = (
    ("pyodide-LICENSE.txt",
     f"https://raw.githubusercontent.com/pyodide/pyodide/{PYODIDE_VERSION}/LICENSE",
     "1f256ecad192880510e84ad60474eab7589218784b9a50bc7ceee34c2b91f1d5"),
    ("CPython-LICENSE.txt",
     f"https://raw.githubusercontent.com/python/cpython/v{CPYTHON_VERSION}/LICENSE",
     "b0e25a78cffb43f4d92de8b61ccfa1f1f98ecbc22330b54b5251e7b6ba010231"),
)


def download(url, path, digest):
    """Cache only complete downloads matching the expected SHA-256 digest."""
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == digest:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    print(f"Fetching {path.name}", flush=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as staged:
        temporary = Path(staged.name)
    try:
        with urlopen(url, timeout=90) as source, temporary.open("wb") as target:
            shutil.copyfileobj(source, target)
        if hashlib.sha256(temporary.read_bytes()).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch for {path.name}")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def collect_runtime_notices(target_dir):
    """Copy exact licenses beside the site and identify the matching runtime source."""
    target = Path(target_dir)
    target.mkdir(parents=True, exist_ok=True)
    sources = []
    for name in ("jupyterlite-core", "jupyterlite-pyodide-kernel"):
        package = distribution(name)
        license_file = next(file for file in package.files
                            if str(file).endswith(".dist-info/licenses/LICENSE"))
        shutil.copyfile(package.locate_file(license_file), target / f"{name}-LICENSE.txt")
        sources.append(f"{name} {package.version}: https://pypi.org/project/{name}/{package.version}/")

    for name, url, digest in REMOTE_NOTICES:
        cached = CACHE / name
        download(url, cached, digest)
        shutil.copyfile(cached, target / name)
    sources.extend((
        f"Pyodide {PYODIDE_VERSION}: https://github.com/pyodide/pyodide/tree/{PYODIDE_VERSION}",
        f"CPython {CPYTHON_VERSION}: https://github.com/python/cpython/tree/v{CPYTHON_VERSION}",
    ))
    (target / "SOURCES.txt").write_text("\n".join(sources) + "\n", encoding="utf-8")
