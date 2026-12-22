# System Architecture

## 1. Introduction

This Readme describes the system architecture plan of the Industrial Motor Health Monitoring and Fault Diagnosis System. 

The architecture consists of a motor monitoring unit, sensor acquisition layer, STM-32 based processing unit, protection mechanism, communication interface, and web based monitoring dashboard.

## 2. Overall System Architecture

The system is divided into five major layers : 

1. Motor Layer
2. Sensor Acquisition Layer
3. Processing and Fault Detection Layer
4. Protection and Communication Layer
5. Application and Visualisation Layer

## 3. System Block Diagram


```mermaid
flowchart TD
    A[12V DC Motor]

    subgraph S["Sensor Acquisition Layer"]
        B[DS18B20 - Temperature]
        C[ADXL345 - Vibration]
        D[ACS712 - Current]
        E[Hall Effect Sensor - RPM]
    end

    A --> B
    A --> C
    A --> D
    A --> E

    B --> F[STM32 Microcontroller]
    C --> F
    D --> F
    E --> F

    subgraph P["Processing Layer"]
        F --> G[Sensor Data Processing]
        G --> H[Fault Detection Logic]
        H --> I[Motor Health Status]
    end

    I --> J[Protection Mechanism]
    J --> K[Motor Cutoff]
    J --> L[Buzzer and LEDs]

    I --> M[UART Communication]
    M --> N[Laptop Gateway]
    N --> O[Web Dashboard]
```

## 4. Functional Description

### 4.1 Motor Layer

A 12 V DC Motor will serve as the physical system under observation.
The motor will be operate under both normal and controlled abnormal conditions to check and verify properly the monitoring system.

### 4.2 Sensor Acquisition Layer

The following sensors are proposed for the time being to account for different motor evaluation parameters : 

- DS18B20 : Measures motor surface temperature.
- ADXL345 : Measures three axis acceleration for vibration monitoring.
- ACS712 : Measures motor current consumption.
- Hall Effect Sensor : Measures rotational speed using magnetic pulse detection.

### 4.3 Processing and Fault Detection Layer

An STM-32 microcontroller programmed in C will perform the following operations : 

- Sensor data acquisition
- Signal filtering and processing.
- Evaluation of operating parameters.
- Threshold-based fault detection.
- Motor health status classification.

### 4.4 Protection and Communication Layer

The system will provide two primary functions : 

**Protection:**
- Motor cutoff during critical fault conditions.
- Buzzer alerts.

**Communication:**:
- UART serial communication between STM-32 and laptop.
- Transmission of sensor readings and fault information.

### 4.5 Application and Visualisation Layer

A laptop gateway will receive serial data and forward it to the web dashboard.

The dashboard will provide the following : 

- Real-Time sensor readings.
- Temperature, vibration, current and RPM graphs.
- Motor health status.
- Fault notifications.
- Historical measurement logs.

The dashboard frontend will be deployed using vercel.

## 5. Data Flow

1. The motor operates under a defined operating condition.
2. Sensors continuosly collect motor parameters.
3. STM32 acquires and processes sensor measurements.
4. Fault detection logic evaluates the measurements.
5. Motor health status is updated.
6. Protective actions are triggered when required.
7. Sensor readings and fault information are transmitted through UART.
8. The laptop gateway forwards the received data.
9. The web dashboard displays the information.

## 6. Design Considerations

- Fault detection and motor protection must operate locally on STM 32.
- Dashboard connectivity must not be required for critical motor protection.
- Sensor data must be filtered to minimise measurement noise.
- Different sampling rates will be used depending on the sensor characteristics.
- UART communication will use a structured data format.
- The system will initially be validated using simulated motor data.
