"""Build the portable toolkit, using committed sources and local build tools."""

import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile


HERE = Path(__file__).resolve().parents[1]
NAME = "ABYSS-0.1.0"
REPOS = ["rift", "parallax", "strata", "abyss"]


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def assemble(destination, work):
    manifest = {}
    prefix = NAME + "/"
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as out:
        for name in REPOS:
            repo = HERE.parent / name
            if git(repo, "status", "--porcelain").strip():
                raise RuntimeError(f"uncommitted changes in {name}")
            manifest[name] = git(repo, "rev-parse", "HEAD").decode().strip()
            if git(repo, "rev-parse", "main") != git(repo, "rev-parse", "HEAD"):
                raise RuntimeError(f"expected a main checkout for {name}")
            sources = git(repo, "archive", "--format=zip", "HEAD")
            with zipfile.ZipFile(io.BytesIO(sources)) as snapshot:
                for file in snapshot.infolist():
                    if file.is_dir():
                        continue
                    target = zipfile.ZipInfo(prefix + name + "/" + file.filename, file.date_time)
                    target.external_attr = file.external_attr
                    target.create_system = 3
                    out.writestr(target, snapshot.read(file), compress_type=zipfile.ZIP_DEFLATED)
            bundle = work / (name + ".bundle")
            git(repo, "bundle", "create", str(bundle), "main", "HEAD")
            out.write(bundle, prefix + "history/" + bundle.name)
            subprocess.run([sys.executable, "-m", "pip", "wheel", "--quiet", "--no-index",
                            "--no-deps", "--no-build-isolation", "--wheel-dir", str(work), "."],
                           cwd=repo, check=True)
        for wheel in sorted(work.glob("*.whl")):
            out.write(wheel, prefix + "wheels/" + wheel.name)
        out.writestr(prefix + "repositories.json", json.dumps(manifest, indent=2) + "\n")
        intro = (HERE / "docs" / "start.md").read_text("utf-8")
        intro = intro.replace("(../demo/", "(abyss/demo/").replace(
            "(italiano.md)", "(abyss/docs/italiano.md)")
        out.writestr(prefix + "INIZIA-QUI.md", intro)


def main():
    directory = HERE / "dist"
    directory.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        work = Path(tmp)
        local = work / (NAME + ".zip")
        assemble(local, work)
        final = directory / local.name
        local.replace(final)
        print(final)


if __name__ == "__main__":
    main()
