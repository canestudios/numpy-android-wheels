"""Check the layout and native ELF load alignment of a NumPy Android wheel."""

import sys
from email.parser import BytesParser
from pathlib import Path
from struct import unpack_from
from zipfile import ZipFile


def validate_elf(data: bytes, machine: int, name: str) -> None:
    if len(data) < 64 or data[:6] != b"\x7fELF\x02\x01" or unpack_from("<H", data, 18)[0] != machine:
        raise ValueError(f"Incorrect Android ELF architecture: {name}")
    offset = unpack_from("<Q", data, 32)[0]
    size, count = unpack_from("<HH", data, 54)
    if size != 56 or offset < 64 or offset + size * count > len(data):
        raise ValueError(f"Invalid ELF program header table: {name}")
    loads = 0
    for pos in range(offset, offset + size * count, size):
        kind, _, file_offset, address, _, _, _, alignment = unpack_from("<IIQQQQQQ", data, pos)
        if kind == 1:
            loads += 1
            if alignment < 16384 or (address - file_offset) % 16384:
                raise ValueError(f"Android ELF load segment is not 16 KiB aligned: {name}")
    if not loads:
        raise ValueError(f"No ELF load segments in {name}")


def verify(wheel: Path) -> None:
    name, version, python, abi, platform = wheel.stem.split("-")
    if name != "numpy":
        raise ValueError(f"Expected a NumPy wheel: {wheel.name}")
    machine = {"android_26_arm64_v8a": 183, "android_26_x86_64": 62}[platform]
    with ZipFile(wheel) as package:
        names = package.namelist()
        metadata_path = f"numpy-{version}.dist-info/METADATA"
        wheel_path = f"numpy-{version}.dist-info/WHEEL"
        if names.count(metadata_path) != 1 or names.count(wheel_path) != 1:
            raise ValueError("Expected a single NumPy METADATA and WHEEL")
        parser = BytesParser()
        metadata = parser.parsebytes(package.read(metadata_path))
        if metadata.get_all("Name") != ["numpy"] or metadata.get_all("Version") != [version]:
            raise ValueError("Incorrect NumPy metadata identity")
        tag = f"{python}-{abi}-{platform}"
        if parser.parsebytes(package.read(wheel_path)).get_all("Tag") != [tag]:
            raise ValueError(f"Incorrect Android wheel tag. Expected {tag}.")
        if "numpy/_core/include/numpy/arrayobject.h" not in names:
            raise ValueError("NumPy headers are missing")
        if not any(".dist-info/licenses/" in name and not name.endswith("/") for name in names):
            raise ValueError("NumPy license notices are missing")
        if not any(name.startswith("numpy/_core/_multiarray_umath.") and name.endswith(".so") for name in names):
            raise ValueError("NumPy's core extension is missing")
        for name in names:
            if name.endswith(".so"):
                validate_elf(package.read(name), machine, name)
    print(f"Verified {wheel.name}")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
