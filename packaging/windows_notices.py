"""Collect redistribution notices for the Windows release beside the executable."""
from importlib.metadata import distribution
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import sys

ROOT = Path(__file__).resolve().parent.parent
DISTRIBUTIONS = (
    "matplotlib", "numpy", "pillow", "contourpy", "cycler", "fonttools",
    "kiwisolver", "packaging", "pyparsing", "python-dateutil", "six",
    "pyinstaller", "certifi", "charset-normalizer", "setuptools", "typing-extensions",
)


def main():
    output = ROOT / "dist" / "Windows-third-party-notices.zip"
    python = Path(sys.base_prefix)
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        archive.write(ROOT / "LICENSE", "Phasor Calculator/LICENSE")
        archive.write(python / "LICENSE.txt", "Python/LICENSE.txt")
        for path in sorted((python / "tcl").rglob("license.terms")):
            archive.write(path, "Tcl-Tk/" + path.relative_to(python / "tcl").as_posix())
        for name in DISTRIBUTIONS:
            package = distribution(name)
            notices = [f for f in package.files or ()
                       if any(term in f.name.lower() for term in ("license", "copying", "notice"))
                       and package.locate_file(f).is_file()]
            if not notices:
                raise RuntimeError(f"No redistribution notices found for {name}")
            for file in notices:
                archive.write(package.locate_file(file), f"{name}/{file.as_posix()}")
    print(output.name)


if __name__ == "__main__":
    main()
