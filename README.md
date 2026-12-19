# Ampminer-hat

![Ampminer-hat with its touchscreen, mounted on an Amlogic control board](doc/ampminer.png)

Ampminer-hat is a USB-connected accessory board for Amlogic A113D miner control boards. It mounts above the control board on standoffs and adds a touchscreen, a USB hub with a port for a WiFi dongle, and an ESP32-S3 that drives the display.

The hat connects to the control board with a single USB cable. Everything on the hat (the ESP32 and the USB-A port) appears to the control board behind one USB 2.0 hub.

## What's on the board

| Block | Part | Notes |
|---|---|---|
| USB hub | TI TUSB4041I | 4-port USB 2.0 hub. Upstream on USB-C (J1), port 1 to the ESP32, port 2 to the USB-A socket. Ports 3 and 4 are unused. |
| Microcontroller | ESP32-S3-WROOM-1U-N16R8 | 16 MB flash, 8 MB PSRAM, U.FL antenna connector. Drives the LCD and touch panel. |
| Display connector | 40-pin 0.5 mm FPC (J2) | 4.3" 800×480 RGB565 panel (ST7262). |
| Touch connector | 6-pin 0.5 mm FPC (J3) | GT911 capacitive touch over I²C. |
| Backlight driver | TI TPS61160A | Boost LED driver, 40 mA, PWM dimmed from the ESP32. |
| USB-A socket | USB1 | For a USB WiFi dongle. 5 V through a 1.1 A resettable fuse, with ESD protection on the data lines. |
| Power | 2 × TI TPS62933 | 12 V in, 5 V and 3.3 V out. A TLV75801P LDO makes 1.1 V for the hub core. |

## Connectors

| Ref | Function |
|---|---|
| J1 | USB-C, upstream to the control board |
| USB1 | USB-A, downstream (WiFi dongle) |
| J2 | LCD, 40-pin FPC |
| J3 | Touch panel, 6-pin FPC |
| J4, J6 | 12 V power, 6-pin. The two are wired together, so either can be the input: PSU → Ampminer-hat on one, Ampminer-hat → control board on the other. |
| J15 | ESP32 UART0 debug header |
| J16 | UART to the control board (Linux console side) |
| J21 | I²C, ESP32 as slave to a master on the control board |
| SW1 / SW2 | ESP32 reset (EN) / BOOT |

Test pads are provided for GND, 12 V, 5 V and 3.3 V.

## ESP32-S3 pin assignment

| Function | GPIO |
|---|---|
| LCD B3–B7 | 14, 38, 18, 17, 10 |
| LCD G2–G7 | 39, 0, 45, 48, 47, 21 |
| LCD R3–R7 | 1, 2, 42, 41, 40 |
| LCD PCLK / DE / HSYNC / VSYNC | 7 / 5 / 46 / 3 |
| Touch SDA / SCL / IRQ / RST | 8 / 9 / 4 / 6 |
| Backlight PWM | 15 |
| I²C slave SDA / SCL (J21) | 11 / 12 |
| UART to control board TX / RX (J16) | 13 / 16 |
| USB D− / D+ (to hub port 1) | 19 / 20 |
| UART0 TX / RX (J15) | 43 / 44 |

## Firmware

TBD. There is no firmware for the hat yet.

## Programming the ESP32

The ESP32-S3 is flashed over USB from the control board, through the hub, using the chip's built-in USB-Serial-JTAG interface. No separate programmer is needed. If the module does not enter the bootloader on its own, hold BOOT (SW2) and tap reset (SW1).

## PCB

- 6 layers: signal / ground / 3.3 V / signal / ground / signal
- Designed for JLCPCB: 0.2 mm minimum track, 0.3 mm minimum hole
- USB pairs are routed as coupled differential pairs with matched via counts
- Silkscreen reference designators are hidden; use the KiCad board file or assembly outputs to locate parts

The LCD mounts above the hat, so J2 and J3 use the contact side and pin order that suit a flex folded down from the panel's bottom edge.

## Repository layout

| Path | Contents |
|---|---|
| `ampminer-hat.kicad_pro`, `.kicad_sch`, `.kicad_pcb` | KiCad project, schematic and board |
| `ampminer.pretty`, `bitaxe.pretty` | Project footprint libraries |
| `ampminer.kicad_sym`, `bitaxe.kicad_sym` | Project symbol libraries |
| `3d/` | 3D models referenced by the footprints |
| `doc/` | Renders and mechanical reference files, including the control-board and stack-up CAD in `doc/amlogic/` |
| `Manufacturing/` | Fabrication outputs |

The project is drawn in KiCad 10.

## License

CERN Open Hardware Licence Version 2 – Strongly Reciprocal. See [LICENSE](LICENSE).
