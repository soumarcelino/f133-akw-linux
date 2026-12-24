"""Personalize the image locally. Keep the same identity across rebuilds."""
import argparse
import base64
import getpass
import hashlib
import re
import secrets
import struct
import subprocess
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("root", type=Path)
parser.add_argument("--offline", action="store_true")
args = parser.parse_args()
etc = args.root / "etc"
out = Path("out")


def run(*cmd, data=None):
    return subprocess.check_output(cmd, input=data)


def field(value):
    return struct.pack(">I", len(value)) + value


if not args.offline:
    country = input("Country code (two letters): ").strip().upper()
    if not re.fullmatch("[A-Z]{2}", country):
        parser.error("Expected a two-letter country code.")
    config = f"ctrl_interface=/run/wpa_supplicant\ncountry={country}\n"
    for priority in (20, 10):
        ssid = input("Wi-Fi SSID: " if priority == 20 else "Fallback SSID [optional]: ").encode()
        if priority == 10 and not ssid:
            break
        if not 1 <= len(ssid) <= 32:
            parser.error("SSID must be 1–32 bytes.")
        password = getpass.getpass("WPA2 passphrase: ").encode()
        if not 8 <= len(password) <= 63:
            parser.error("Passphrase must be 8–63 bytes.")
        psk = hashlib.pbkdf2_hmac("sha1", password, ssid, 4096, 32)
        config += f"network={{\n ssid={ssid.hex()}\n psk={psk.hex()}\n priority={priority}\n}}\n"
    (etc / "wifi.conf").write_text(config)

client = out / "id_akw"
if not client.exists():
    run("ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "akw", "-f", str(client))
(args.root / "root/.ssh/authorized_keys").write_bytes(run("ssh-keygen", "-y", "-f", str(client)))

host = out / "hostkey"
if not host.exists():
    der = run("openssl", "genpkey", "-algorithm", "ED25519", "-outform", "DER")
    public = run("openssl", "pkey", "-inform", "DER", "-pubout", "-outform", "DER", data=der)
    host.write_bytes(field(b"ssh-ed25519") + field(der[-32:] + public[-32:]))
key = host.read_bytes()
(etc / "hostkey").write_bytes(key)
blob = base64.b64encode(field(b"ssh-ed25519") + field(key[-32:])).decode()
(out / "known_hosts").write_text(f"akw ssh-ed25519 {blob}\n")
console = out / "console-password"
if not console.exists():
    console.write_text(secrets.token_hex(12) + "\n")
digest = run("openssl", "passwd", "-6", "-stdin", data=console.read_bytes()).decode().strip()
(etc / "shadow").write_text(f"root:{digest}:20000:0:99999:7:::\n")
