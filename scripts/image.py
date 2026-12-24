"""Pack redundant boot stages and two ext4 filesystems into a raw SD image."""
import struct
import sys
from pathlib import Path

work = Path(sys.argv[1])
boot = Path("boot")
image = bytearray(58 << 20)
for index, start in [(0, 36), (2, 47)]:
    struct.pack_into("<B3sB3sII", image, 446 + index * 16, 0, bytes.fromhex("feffff"),
                     0x83, bytes.fromhex("feffff"), start * 2048, 11 * 2048)
image[510:512] = b"\x55\xaa"
for path, start, end in [
    (boot / "boot0_sdcard.fex", 8, 128),
    (boot / "boot0_sdcard.fex", 128, 16400),
    (boot / "boot_package.fex", 16400, 25600),
    (boot / "boot_package.fex", 25600, 36864),
    (work / "root.ext4", 36864, 48128),
    (work / "data.ext4", 48128, 59392),
]:
    data = path.read_bytes()
    if not 0 < len(data) <= (end - start) * 1024:
        raise ValueError(f"Invalid size: {path}")
    image[start * 1024:start * 1024 + len(data)] = data
(work / "akw.img").write_bytes(image)
