# F133 AKW Linux

MicroSD Linux for **AKW-XFH-BX-AKW** head units with the Allwinner F133 (D1s).

Linux 7.2.7-akw · LVGL touchscreen UI · 1024 × 600 · 2.4/5 GHz Wi-Fi · SSH/SFTP · USB console

## Build

On Arch Linux, run from the repository root:

```sh
sudo pacman -S --needed bash coreutils tar gzip python openssl openssh fakeroot e2fsprogs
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

## Hardware

### AKW-XFH-BX-AKW

| Component | Identification | Interface |
| --- | --- | --- |
| SoC | Allwinner F133 / D1s · `allwinner,sun20i-d1s` | Single-core 64-bit RISC-V · RV64IMAFDC · 1,008 MHz boot setting |
| RAM | 64 MiB DDR2 | 528 MHz boot setting |
| Factory storage | 16 MiB SPI NOR | SPI0 · PC2–PC7 |
| microSD | MMC0 · `0x04020000` | 4-bit · PF0–PF5 · PF6 card detect |
| LCD | `HE0801A068` · `akw,he0801a068` | 4-lane MIPI DSI · PD0–PD9 |
| Backlight | PWM7 · 100 kHz · inverted polarity | PD22 PWM · PG15 enable |
| Touch | Goodix ID `963` · version `1001` | TWI3 · `0x5D` · PG10/PG11 · PG7 IRQ · PG8 reset |
| Wi-Fi | AIC8800D80 · SDIO IDs `C8A1:0082`, `C8A1:0182` | MMC1 · `0x04021000` · PG0–PG5 · 25 MHz limit |
| Micro-USB | MUSB · Linux CDC ACM gadget · default VID:PID `0525:A4A7` | Device `ttyGS0` · host `ttyACM0` |

Linux reports the touch controller as `0-005d` on `/dev/input/event0`. The [device tree](board/akw.dts) uses the `goodix,gt967` driver binding. Wi-Fi was tested on channel 36 (5,180 MHz) with `aic8800_bsp` and `aic8800_fdrv`.

<details>
<summary>Factory firmware, peripheral IDs and pinout</summary>

| Firmware | Build ID |
| --- | --- |
| Melis OS | `F133-20220107` |
| Application | `F133-AKW-XFH-BX-AKW-20250523-1422` |
| MCU | `AB5301_WIFI_20241218_1612` |

These values come from the factory configuration. Numeric selectors identify firmware settings, not chip part numbers.

| Peripheral | Firmware reference | Routing |
| --- | --- | --- |
| MCU | AB5301 family candidate · `mcuChip=2` · `XFH5301B.bin` | `/dev/uart1` · PG12 TX / PG13 RX |
| Audio | `audioChip=3` · `codec_used=0` | — |
| Radio | `radioModule=2` | — |
| Bluetooth | `btModule=1` · `btHeadsetModule=0` | Headset setting: UART3 · PB6 TX / PB7 RX |
| Wi-Fi | `wifi_mod_sel=3` · `wifi_sdc_id=1` | PG0 CLK · PG1 CMD · PG2–PG5 D0–D3 |
| CarPlay | `/dev/twi2` | PE12 SCL / PE13 SDA |
| I²C0 | TWI0 · shared with USB VBUS control and detection | PB3 SCL / PB2 SDA |
| I²C1 | TWI1 | PE0 SCL / PE1 SDA |
| UART4 | `/dev/uart4` | PE4 TX / PE5 RX |
| SPI0 | NOR flash | PC2 CLK · PC3 CS · PC4 MOSI · PC5 MISO · PC6 WP · PC7 HOLD |
| MMC0 | microSD | PF0 D1 · PF1 D0 · PF2 CLK · PF3 CMD · PF4 D3 · PF5 D2 |

**Panel timing:** 51 MHz pixel clock, 59.76 Hz. Horizontal (active/front porch/sync/back porch): `1024/184/12/124`. Vertical: `600/14/2/19`.

**Video candidates:** the factory firmware references the TP2804 decoder and OV5640/OV5647 sensors. These are firmware references only.

</details>

## Components

The builder combines prebuilt boot and runtime files with the settings in [system](system/).
See [board](board/) for the device tree and kernel configuration.

Based on [hz-b500-buildroot](https://github.com/Gamadril/hz-b500-buildroot/tree/31ac3b8d7e04f22d2c8684c12a1c1afff8904d67) and [AIC8800](https://github.com/friendlyarm/aic8800/tree/17b18a83234641f792113ebe5ccbdfef9799d702).
