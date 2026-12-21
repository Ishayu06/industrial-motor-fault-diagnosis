# Industrial Motor Health Monioring and Fault Diagnosis System

## Project Overview

This project aims to develop an STM-32 based industrial motor health monitoring and intelligent fault diagnosis system.

The system will monitor important motor parameters such as temperature, vibration, current consumption, and rotational speed.

An STM-32 microcontroller programmed using Embedded C will acquire and process sensor data, detect potential faults, and trigger appropriate protective actions.

A web-based dashboard will provide real-time visualisation of sensor readings, motor health status, fault alerts, and historical data.

This project initially be developed using a virtual motor simulation before progressing towards a physical prototype.


## Objectives

- Monitor motor temperature, vibration, current, and RPM.
- Detect abnormal operating conditions such as overheating, overload, mechanical imbalance, and motor stalling.
- Develop sensor acquisition and fault-detection firmware using Embedded C.
- Implement protective mechanisms such as alerts and motor cutoff.
- Develop a web dashboard for real-time monitoring and visualisation.
- Validate the system through simulation and physical experimentation.

## Technologies and Tools

- **Microcontroller:** STM32
- **Programming Language:** Embedded C
- **Firmware Development:** STM32CubeIDE
- **Dashboard:** HTML, CSS, JavaScript
- **Data Visualisation:** Chart.js
- **Version Control:** Git and GitHub
- **Deployment:** Vercel

## Project Structure

```text
Industrial-Motor-Fault-Diagnosis/
│
├── firmware/
│   ├── Core/
│   └── Drivers/
│
├── simulation/
│   ├── motor_model/
│   └── fault_scenarios/
│
├── dashboard/
│
├── circuit_design/
│   └── schematics/
│
├── documentation/
│   └── weekly_logs/
│   └── system_requirements.md/
│
└── README.md
```

## Contributors 

- Ishayu Basu - 24BEI0066
- Adhrit Ghosh - 24BEI0070
- Ananya Misra - 24BEI0075
- Riya Sahay - 24BEI0054