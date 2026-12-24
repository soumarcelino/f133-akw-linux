# F133 AKW Linux

MicroSD Linux for **AKW-XFH-BX-AKW** head units with the Allwinner F133 (D1s).

Linux 7.2.7-akw · English LVGL touchscreen UI · 1024 × 600 · 2.4/5 GHz Wi-Fi · SSH/SFTP · USB console

## Build

On Debian 12 or Ubuntu 24.04, clone this repository and run from its root:

```sh
sudo apt install bash coreutils tar gzip python3 openssl openssh-client fakeroot e2fsprogs
./build
```

Enter your country code, preferred WPA2 network and optional fallback network.
Use `./build --offline` for USB-only access.

## Boot

1. Select `out/akw.img` in Raspberry Pi Imager using **Use custom**.
2. Verify the target microSD card and write the image. This erases the selected card.
3. Insert the card with the unit powered off, then power on.

To boot the factory system, power off and remove the card.

## Access

Find `f133-akw` in your router’s DHCP leases. Replace `DEVICE_IP` with its address:

```sh
ssh -F scripts/ssh.conf DEVICE_IP
sftp -F scripts/ssh.conf DEVICE_IP
```

For USB serial, open `/dev/ttyACM0` at 115200 baud. Log in as `root` with the password in `out/console-password`.

Keep `out/` private. It contains your personalized image and keys, which are reused across builds.

## Components

The builder combines prebuilt boot and runtime files with the settings in [system](system/).
See [board](board/) for the device tree and kernel configuration.

Based on [hz-b500-buildroot](https://github.com/Gamadril/hz-b500-buildroot/tree/31ac3b8d7e04f22d2c8684c12a1c1afff8904d67) and [AIC8800](https://github.com/friendlyarm/aic8800/tree/17b18a83234641f792113ebe5ccbdfef9799d702).
