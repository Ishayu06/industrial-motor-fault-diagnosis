# Microcontroller Selection

## Candidate 1: STM32F103C8T6 (Blue Pill)

- Architecture: ARM Cortex-M3
- Clock Frequency: 72 MHz
- Flash Memory: 64 KB
- SRAM: 20 KB
- ADC: 12-bit
- Communication: UART, SPI, I2C
- Debugging: External ST-Link via SWD

## Candidate 2: STM32F401RE (NUCLEO-F401RE)

- Architecture: ARM Cortex-M4
- Clock Frequency: 84 MHz
- Flash Memory: 512 KB
- SRAM: 96 KB
- ADC: 12-bit
- Communication: UART, SPI, I2C
- Debugging: Onboard ST-LINK

## Final Selection

Proposed MCU: STM32F103C8T6

Reason:
The STM32F103C8T6 provides sufficient processing capability,
GPIO pins, ADC channels, timers and communication peripherals
for the proposed motor health monitoring system, while keeping
the hardware cost low.