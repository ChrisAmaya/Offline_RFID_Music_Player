# Breadboard Power Distribution Plan

The current hardware plan is to use modular snap-together solderless breadboards for distributing power, not a custom PCB. GPIO and signal wires should continue directly between the Raspberry Pi and their modules; the breadboard is only for shared power and ground connections.

## Rails

- Raspberry Pi 3.3 V (physical pin 1 or 17) to a clearly marked 3.3 V rail.
- Raspberry Pi 5 V (physical pin 2 or 4) to a separate, clearly marked 5 V rail.
- Raspberry Pi GND to the ground rail. Connect additional Pi ground pins if the wiring/current needs justify it.
- Keep the 3.3 V and 5 V rails physically distinct. Never bridge them together.

## Existing Module Connections

- RC522 logic and supply use 3.3 V and GND; its SPI signals remain wired directly to the configured Pi pins.
- PCF8591 module supply must match the specific board's supported voltage; its I2C signals remain directly wired to Pi GPIO 2/3.
- Buttons, shuffle LED control, and other GPIO signals remain direct-to-Pi wiring. The power distribution board/rails do not carry these signals.

## Safety and Reliability

- A solderless breadboard is for low-current prototyping, not a permanent high-current power bus. Check the breadboard and jumper-wire current ratings and stay within the Pi supply and 3.3 V regulator limits.
- Do not use the breadboard rails to carry the HiFiBerry's power or Pi input power unless the exact board, contacts, and wiring are rated for that current. Power the Pi using its approved input.
- Mark the rails at both ends and use consistent wire colors. Check for shorts between 3.3 V, 5 V, and GND before connecting modules or powering the Pi.
- If the design later needs a permanent harness, a soldered perfboard or rated distribution terminal block can replace the solderless breadboard after the wiring and current requirements are validated.
