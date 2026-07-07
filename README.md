# Turbo Touch: ESP32-S3 4.3LCD-ST7262-GT911 Touch Display for Bitaxe

Turbo Touch is an open hardware project featuring an ESP32-S3 microcontroller driving a 4.3LCD-ST7262-GT911 capacitive touch display. This accessory is designed specifically for the Bitaxe ecosystem, utilizing the Bitaxe Accessory Port (BAP). Turbo Touch is the first accessory to leverage the BAP, enabling new interactive and display capabilities for Bitaxe-based projects.

## Features

- **ESP32-S3** microcontroller for high-performance touch and display control
- **GT911** capacitive touch controller for responsive multi-touch input
- **Bitaxe Accessory Port (BAP)** interface for seamless integration with Bitaxe devices
- Open hardware design under the CERN-OHL-S v2 license

## Repository Contents

- [`turbo-touch.kicad_sch`](turbo-touch.kicad_sch ) – KiCad schematic for the Turbo Touch board
- [`turbo-touch.kicad_pcb`](turbo-touch.kicad_pcb ) – KiCad PCB layout
- [`3d`](3d ) – 3D models of components for enclosure and mechanical design
- [`bitaxe.pretty`](bitaxe.pretty ) – Custom KiCad footprints
- [`datasheets`](datasheets ) – Datasheets for key components
- [`Manufacturing`](Manufacturing ) – Files for PCB fabrication and assembly
- [`Original`](Original ) – Reference and legacy files
- [`LICENSE`](LICENSE ) – CERN Open Hardware Licence Version 2 - Strongly Reciprocal (CERN-OHL-S)

## Getting Started

1. **Hardware**
   - Download the KiCad project files and open them in [KiCad](https://kicad.org/).
   - Review the schematic and PCB layout.
   - Use the files in the [`Manufacturing`](Manufacturing ) directory to order PCBs and assemble the board.

2. **Firmware**
   - Develop firmware for the ESP32-S3 to interface with the GT911 touch controller and communicate with the Bitaxe host via BAP.
   - Example libraries:
     - [GT911-Firmware](https://github.com/bitaxeorg/4.3LCD-ST7262-GT911)
     - [GT911 Arduino Library](https://placeholder.com)

3. **Integration**
   - Connect Turbo Touch to your Bitaxe device using the BAP connector.
   - Power up and test touch functionality.

## License

This project is licensed under the CERN-OHL-S v2, ensuring that all modifications and derivatives remain open and accessible to the community.

## Contributing

Contributions are welcome! Please open issues or submit pull requests for improvements, bug fixes, or new features.

---

**Turbo Touch** is an open hardware project—help us make Bitaxe even more interactive!

---

For more information about Bitaxe and the BAP standard, visit the [Bitaxe GitHub repository](https://github.com/bitaxeorg/bitaxegamma/).
