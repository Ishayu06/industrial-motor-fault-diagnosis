# System Requirements and Initial Design

## 1. Project Overview

The Industrial Motor Health Monitoring and Fault Diagnosis System aims to monitor the operating condition of an electric motor using multiple sensors and identify abnormal operating conditions in real time.

The proposed system will use an STM32 microcontroller programmed in Embedded C to acquire sensor data, process measurements, detect faults, and initiate protective actions.

A web-based dashboard will provide real-time visualisation of motor parameters, operating status, and fault alerts.

The initial physical prototype will use a small 12V DC motor.

## 2. System Objectives

- Monitor motor temperature, vibration, current consumption, and rotational speed.
- Identify abnormal motor operating conditions.
- Implement sensor data acquisition using STM32.
- Develop fault detection algorithms using Embedded C.
- Trigger alerts and protective actions during critical conditions.
- Visualise sensor readings and fault information through a web dashboard.
- Validate the system through virtual simulation and physical experimentation.

## 3. Monitored Parameters

| Parameter | Measurement | Purpose | 
| --- | --- | --- |
| Temperature | Degree Celsius (°C) | Monitor Motor Heating |
| Vibration | Accelaration (m/s²) | Identify abnormal mechanical vibrations |
| Current | Ampere (A) | Monitor electrical load |
| Rotational Speed | Revolutions per minute (RPM) | Monitor motor speed and detect stalling | 

## 4. Proposed Sensor Selection

| Sensor | Parameter | Interface |
| --- | --- | --- |
| DS18B20 | Temperature | 1-Wire |
| ADXL345 | Vibration | I2C/SPI |
| ACS712 | Current | Analog output |
| Hall Effect Sensor | RPM | Digital Input / Interrupt |

These sensors are for the time being preliminary selections and are subject to modification after taking into account measurement ranges, compatibility, accuracy and cost.

## Fault Detection Requirements 

| Fault Conditon | Detection Method | Expected System Response | 
| --- | --- | --- |
| Overheating | Temperature exceeds defined threshold | Generate warning or critical alert |
| Mechanical Imbalance | Vibration magnitude exceeds normal operating baseline |  Generate vibration fault alert | 
| Excessive Loading | Motor current exceeds expected operating range | Generate overload alert |
| Motor Stalling | RPM falls significantly while the motor is commanded to run | Generate stall alerts and intitiate protection |
| Overcurrent | Current exceeds the configured safety threshold | Trigger critical alert and motor cutoff | 

## 6. System Operating States

The system will initially implement three operating states:

### 6.1 Normal State
- All monitored parameters remain within acceptable operating ranges.
- Motor operates normally.
- Dashboard displays healthy operating status.

### 6.2 Warning State
- One or more parameters exceed their normal operating ranges.
- Dashboard generates a warning notification.
- Motor operation may continue depending on the detected condition.

### 6.3 Critical Fault State
- A parameter crosses a predefined critical threshold or a severe fault is detected.
- The system generates a critical alert.
- Protective action, such as motor cutoff, is initiated where appropriate.

## 7. Proposed Hardware Components

- STM32 microcontroller development board.
- 12V DC motor.
- DS18B20 temperature sensor.
- ADXL345 accelerometer module.
- ACS712 current sensor module.
- Hall-effect sensor and magnet for RPM measurement.
- MOSFET-based motor driver circuit.
- Buzzer and status LEDs.
- Regulated power supply.
- Connecting wires and supporting components.

## 8. Software and Development Tools

| Tool / Technology | Application |
|---|---|
| Embedded C | Firmware development |
| STM32CubeIDE | STM32 development and debugging |
| Git and GitHub | Version control and collaboration |
| HTML, CSS, JavaScript | Dashboard development |
| Chart.js | Sensor data visualisation |
| Vercel | Dashboard deployment |
| KiCad | Circuit schematic design |

## 9. Initial System Workflow

1. Sensors continuously acquire motor operating parameters.
2. STM32 collects and processes sensor measurements.
3. Firmware evaluates the measurements against predefined fault conditions.
4. The system determines the current motor health status.
5. Alerts and protective actions are triggered when necessary.
6. Sensor readings and fault information are transmitted to the monitoring dashboard.
7. The dashboard displays real-time measurements, graphs, and system status.

## 10. Design Considerations

- Sensor measurements must be filtered to reduce noise.
- Fault detection should use appropriate thresholds and time-based confirmation.
- Hysteresis should be implemented to prevent repeated switching between operating states.
- Sensor sampling rates should account for the different response characteristics of temperature, vibration, current, and RPM.
- Hardware protection must be considered independently of dashboard connectivity.
- The system should be developed and validated through simulation before physical integration.  


## 12. Simulation-First Development Strategy

The project will follow a simulation-first development approach to minimise hardware expenditure and identify potential compatibility issues before physical implementation.

The RS-555 12V brushed DC motor has been selected as the provisional motor model for the project.

The initial simulation will represent motor operating parameters such as:

- Rotational speed (RPM)
- Current consumption
- Operating temperature
- Vibration magnitude

Different operating conditions and fault scenarios will be introduced through software-based fault injection.

The proposed sensor and motor combination will be evaluated based on:

- Measurement range compatibility.
- Electrical interface requirements.
- STM32 peripheral compatibility.
- Sampling rate requirements.
- Fault detection performance.

Hardware components will be purchased only after the simulation and preliminary design stages have been completed.

The final physical prototype will be used to validate the simulated behaviour and evaluate the performance of the complete monitoring system.

**Note:** Simulation results will not be treated as a substitute for physical electrical, thermal and mechanical validation.
