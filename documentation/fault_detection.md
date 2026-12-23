
# Fault Detection Logic

## 1. Overview

This document describes the proposed fault detection logic for the Industrial Motor Health Monitoring and Fault Diagnosis System.

The system monitors four primary parameters:

- Motor temperature
- Motor vibration
- Motor current
- Motor RPM

The STM32 microcontroller processes sensor readings, identifies abnormal operating conditions and initiates appropriate protective actions.

The detection logic uses threshold-based monitoring, hysteresis, filtering and time-based confirmation wherever necessary to minimise false fault detection.

**Note:** All numerical thresholds and time intervals mentioned below are provisional and will be validated through simulation and physical testing.

## 2. Temperature Monitoring

**Sensor:** DS18B20

Temperature monitoring is based on threshold detection.

### Proposed Logic

- Normal: Temperature below 65°C.
- Warning: Temperature reaches 65°C.
- Approaching critical: Temperature reaches approximately 82°C.
- Emergency: Temperature reaches 85°C, triggering immediate motor shutdown.

When the temperature reaches the approaching-critical region, a 5-second observation period may be initiated.

However, reaching the emergency threshold must trigger shutdown immediately, without waiting for the observation period.

Hysteresis will be implemented to prevent repeated switching between operating states when temperature fluctuates near a threshold.

An invalid or disconnected temperature sensor must be treated as a sensor fault and handled through a fail-safe response.

## 3. Vibration Monitoring

**Sensor:** ADXL345 (3-axis accelerometer)

The accelerometer measures vibration along three axes.

The system will calculate the Root Mean Square (RMS) acceleration over a defined sampling window to evaluate vibration severity.

### Proposed Logic

- Normal: Vibration below the calibrated warning threshold.
- Warning: Vibration crosses the warning threshold.
- Critical: Vibration crosses the critical threshold.
- Emergency: Vibration exceeds a separately calibrated emergency threshold.

Warning detection will occur as soon as a completed RMS measurement window crosses the warning threshold.

If critical vibration persists for 3 seconds, the system will initiate motor shutdown.

An emergency vibration condition will bypass the confirmation timer and trigger immediate shutdown.

Hysteresis and baseline calibration will be used to reduce false alarms.

## 4. Current Monitoring

**Sensor:** ACS712 (variant to be finalised)

Motor current will be monitored through the analogue output of the current sensor using the STM32 ADC.

### Proposed Logic

- Normal: Current remains within the expected operating range.
- Warning: Current exceeds the calibrated overload threshold continuously for 2 seconds.
- Protective shutdown: If the overload condition continues for another 2 seconds after warning confirmation, the motor will be shut down.
- Severe overcurrent: A separately calibrated severe overcurrent threshold will trigger immediate shutdown.

The system will account for temporary startup inrush current using an appropriate startup grace period or startup current profile.

Severe overcurrent protection must remain active during startup.

Hardware-level protection, such as an appropriately rated fuse or current protection circuit, will supplement firmware protection.

## 5. RPM Monitoring

**Sensor:** A3144 Hall-effect sensor with a shaft-mounted magnet.

The Hall-effect sensor generates pulses as the magnet passes its sensing region.

The STM32 will calculate motor RPM by measuring pulse frequency.

For one magnet per revolution:

RPM = 60 × Pulse Frequency (Hz)

### Proposed Logic

- Motor OFF: Stall detection remains inactive.
- Motor ON with normal RPM: Normal operation.
- RPM drops below the minimum calibrated threshold: Start a confirmation timer.
- RPM remains below the threshold for 1 second: Confirm stall and initiate motor shutdown.
- RPM recovers before confirmation: Reset the timer and continue monitoring.

A startup grace period will prevent normal motor acceleration from being incorrectly identified as a stall.

Severe overcurrent will independently trigger immediate shutdown, regardless of the RPM confirmation timer.

## 6. General Fault Handling Principles

The following principles will apply across all monitoring parameters:

1. Critical protection decisions must be handled locally by the STM32.
2. The dashboard must not be responsible for initiating essential motor protection.
3. Hysteresis will be used where appropriate to prevent rapid state switching.
4. Filtering and measurement windows will be selected according to the characteristics of each sensor.
5. Sensor disconnection or invalid readings must be identified and handled safely.
6. Emergency conditions must bypass ordinary confirmation delays.
7. Fault events and relevant sensor readings should be recorded for subsequent analysis.

## 7. Validation Strategy

The proposed detection logic will first be evaluated using a virtual motor model and software-based fault injection.

The simulation will include:

- Gradual temperature increase.
- Abnormal vibration conditions.
- Sustained and severe current overload.
- Sudden RPM reduction and motor stall.
- Simultaneous occurrence of multiple fault conditions.

Thresholds, filtering parameters and confirmation intervals will be refined based on simulation results and subsequently validated using the physical motor prototype.


## 8. Fault Prioritisation and Recovery Logic

### 8.1 System Operating States

The system will operate using the following states:

- **NORMAL:** All monitored parameters are within acceptable operating limits.
- **WARNING:** An abnormal condition has been detected, but the motor is permitted to continue running.
- **CRITICAL:** A confirmed serious fault requires protective motor shutdown.
- **EMERGENCY:** A severe fault requires immediate motor shutdown, bypassing ordinary confirmation timers.
- **SENSOR FAULT:** One or more sensors are disconnected, malfunctioning or providing invalid readings. The system initiates a fail-safe response.

When multiple faults occur simultaneously, the highest-severity condition determines the overall system state. All detected faults will be recorded independently.

### 8.2 Fault Prioritisation

The proposed priority order is:

1. Emergency
2. Critical
3. Sensor Fault
4. Warning
5. Normal

Warnings will not automatically stop the motor. Critical and emergency conditions will initiate the appropriate protective shutdown.

### 8.3 Startup Handling

A startup grace period will be implemented to accommodate normal motor acceleration and temporary startup current fluctuations.

Severe overcurrent protection will remain active throughout startup.

### 8.4 Manual Reset and Recovery

The system will implement a latched fault mechanism to prevent automatic motor restart following a protective shutdown.

The recovery sequence will be:

1. A critical or emergency fault is detected.
2. The STM32 initiates motor shutdown and latches the fault.
3. The motor remains OFF even if the abnormal readings subsequently return to normal.
4. The operator investigates and resolves the underlying problem.
5. The operator initiates a reset through a physical reset button or an authorised dashboard command.
6. The STM32 verifies sensor validity and checks whether the required recovery conditions are satisfied.
7. If the conditions are satisfied, the fault latch is cleared and the system enters the READY state.
8. A separate START command is required to operate the motor again.

A reset request will be rejected if the underlying fault remains active or the required recovery conditions are not satisfied.

The reset operation will not modify the configured sensor thresholds or erase the recorded fault history.

### 8.5 Emergency Stop

A physical emergency-stop mechanism will be incorporated into the prototype.

It will provide an independent means of interrupting motor operation without depending on dashboard communication.

The emergency-stop mechanism will require deliberate physical release and reset before normal operation can resume.

### 8.6 Communication Failure

Loss of communication with the dashboard will not interrupt local monitoring or protective functions.

The STM32 will continue acquiring sensor data, evaluating faults and controlling motor protection independently.

The dashboard will reconnect and resume displaying available data when communication is restored.


