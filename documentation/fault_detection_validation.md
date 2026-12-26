# Phase 4 : Fault Injection and Detection Validation

## 1. Introduction

This document presents the implementation and validation of the fault detection and protection mechanisms developed for the given project. 

The objective of this phase was to introduce controlled fault conditions into a created Virtual DC Motor model, evaluate the corresponding sensor responses, implement fault detection techniques and also verify protective actions taken place.

Four faults were implemented : 

1. Mechanical Imbalance
2. Excessive Current/Mechanical Overload
3. Thermal Fault
4. Motor Stall

Each scenario was tested independently through a time-sequenced window which consisted of fault injection, detection, protective shutdown, simulated repair, manual reset and motor restart.

One thing to particularly note would be that the threshold and the numerical parameters taken into consideration for the simulation are strictly on an assumption and rough basis in order to test the sequence of events against the virtual motor and that actual calibration against the motor and sensors are yet to be initiated.

## 2. Fault Detection Parameters

The following thresholds and timing parameters were used during the simulation testing : 

| Fault | Parameter | Value |
|---|---|---|
| Mechanical Imbalance | Warning RMS | 1.5 m/s² |
| Mechanical Imbalance | Critical RMS | 3.0 m/s² |
| Mechanical Imbalance | RMS Window | 0.2 s |
| Mechanical Imbalance | Persistence | 0.5 s |
| Current Overload | Warning Current | 0.75 A |
| Current Overload | Critical Current | 0.90 A |
| Current Overload | Warning Persistence | 1.0 s |
| Current Overload | Critical Persistence | 2.0 s |
| Thermal Fault | Warning Temperature | 70 °C |
| Thermal Fault | Critical Temperature | 85 °C |
| Thermal Fault | Persistence | 1.0 s |
| Motor Stall | RPM Threshold | 50 RPM |
| Motor Stall | Current Threshold | 1.0 A |
| Motor Stall | Persistence | 0.5 s |

### 3.1 Mechanical Imbalance

**Fault mechanism:**

Mechanical imbalance was simulated by increasing the eccentric mass parameter of the vibration model.

- Healthy eccentric mass: 0.001 kg
- Faulty eccentric mass: 0.005 kg

The increased eccentric mass produces greater vibration acceleration during motor rotation.

**Detection mechanism:**

The VibrationDetector calculates RMS acceleration over a sliding time window.

- Warning threshold: 1.5 m/s²
- Critical threshold: 3.0 m/s²
- RMS window: 0.2 seconds
- Persistence: 0.5 seconds

**Observed results:**

| Parameter | Result |
|---|---:|
| Healthy RMS | 0.6994 m/s² |
| Faulty RMS | 3.4887 m/s² |
| RMS increase | 4.99× |
| Warning detection | 3.53 s |
| Critical detection | 3.65 s |

**Protective response:**

Upon reaching the critical vibration threshold, the motor was shut down and the fault was latched.

The simulated mechanical imbalance was subsequently
repaired. The system verified safe motor conditions
before allowing manual fault reset and restart.

**Validation outcome:** Successful.

### 3.2 Current Overload

**Fault mechanism:**

Excessive mechanical load was introduced by increasing the motor load torque to 0.03 Nm.

The increased load caused motor current to rise and
rotational speed to decrease.

**Detection mechanism:**

The CurrentDetector monitors motor current using warning and critical thresholds with persistence timers.

- Warning threshold: 0.75 A
- Critical threshold: 0.90 A
- Warning persistence: 1.0 second
- Critical persistence: 2.0 seconds

**Observed results:**

| Parameter | Result |
|---|---:|
| Applied load torque | 0.03 Nm |
| Warning detection | 8.06 s |
| Critical detection | 9.13 s |
| Current at warning | 1.000 A |
| Current at critical | 1.000 A |

**Protective response:**

The critical current condition triggered motor shutdown and fault latching.

The excessive mechanical load was removed during simulated repair. The system subsequently permitted manual reset and motor restart.

**Validation outcome:** Successful.

### 3.3 Thermal Fault

**Fault mechanism:**

An additional heat source of 300 W was introduced into the motor's thermal model to simulate abnormal heating.

**Detection mechanism:**

The ThermalDetector monitors motor temperature.

- Warning threshold: 70 °C
- Critical threshold: 85 °C
- Warning persistence: 1.0 second
- Critical persistence: 1.0 second

**Observed results:**

| Parameter | Result |
|---|---:|
| Additional heat input | 300 W |
| Warning detection | 30.51 s |
| Temperature at warning | 72.77 °C |
| Critical detection | 35.98 s |
| Temperature at critical | 87.70 °C |

**Protective response:**

The critical temperature condition triggered motor shutdown and fault latching.

The additional heat source was removed during simulated repair. The motor continued cooling due
to thermal inertia.

The system initially rejected the reset request because the motor temperature remained above the
permitted reset threshold of 70 °C.

Once the temperature fell below this threshold and the other safety conditions were satisfied, manual reset and restart were permitted.

**Validation outcome:** Successful.

### 3.4 Motor Stall

**Fault mechanism:**

A mechanical obstruction was simulated by applying a load torque of 0.5 Nm to the motor.

This load exceeded the maximum torque available from the motor under the assumed simulation
parameters, causing the rotor to stop.

**Detection mechanism:**

The StallDetector monitors both rotational speed and motor current.

- RPM threshold: 50 RPM
- Current threshold: 1.0 A
- Persistence: 0.5 seconds

A stall is declared when the motor remains below the RPM threshold while drawing current above
the specified threshold for the required duration.

**Observed results:**

- Stall injection successfully stopped the rotor.
- Motor current increased to 6.000 A.
- Stall detection was triggered.
- Protective shutdown was initiated.

**Protective response:**

The mechanical obstruction was removed during simulated repair. The initial reset request was held pending until the motor satisfied the reset safety conditions.

Manual reset was then successful, followed by a successful motor restart.

**Validation outcome:** Successful.

## 4. Motor Protection and Recovery Mechanism

The system implements a fault-latching mechanism to prevent automatic motor restart following a critical fault condition.

### 4.1 Protective Shutdown

The motor is disabled when a critical fault is detected.

The implemented protection conditions include:

1. Critical vibration level.
2. Motor stall detection.
3. Critical current overload.
4. Critical temperature.

The protection logic checks whether a fault is already latched before initiating another shutdown response.

The current protection priority is:

1. Mechanical vibration
2. Motor stall
3. Current overload
4. Thermal overload

### 4.2 Fault Latching

Once a critical fault is detected:

- Motor operation is disabled.
- The fault is latched.
- Normal operation cannot resume automatically.
- The underlying fault must be addressed before reset.

### 4.3 Simulated Fault Repair

Each fault scenario includes a corresponding repair
operation.

| Fault | Simulated repair |
|---|---|
| Mechanical imbalance | Restore healthy eccentric mass |
| Current overload | Remove excessive mechanical load |
| Thermal fault | Remove additional heat source |
| Motor stall | Remove mechanical obstruction |

### 4.4 Manual Reset and Safety Interlocks

The system permits fault reset only when all required safety conditions are satisfied.

The implemented conditions include:

- Motor speed below 1 RPM.
- Motor current below 0.1 A.
- Vibration RMS below 1.5 m/s².
- Motor temperature below 70 °C.
- Excessive load removed, if applicable.
- Stall obstruction removed, if applicable.

If these conditions are not satisfied, the reset request remains pending.

### 4.5 Motor Restart

A successful reset places the motor in the READY state. The motor remains disabled until a separate operator start request is received. This separates fault recovery from motor restart and prevents unintended automatic restarting.

## 5. Overall Simulation Results

The complete simulation was executed with all four fault scenarios introduced sequentially.

The simulation successfully demonstrated:

- Mechanical imbalance detection.
- Current overload detection.
- Thermal fault detection.
- Motor stall detection.
- Critical fault shutdown.
- Fault latching.
- Simulated repair operations.
- Manual reset with safety verification.
- Controlled motor restart.

### Final Motor Parameters

| Parameter | Final Result |
|---|---:|
| Final motor current | 0.444 A |
| Maximum motor current | 6.000 A |
| Applied load torque | 0.000 Nm |
| Final motor speed | 2122.07 RPM |
| Final motor temperature | 67.800 °C |

### Vibration Analysis

| Parameter | Result |
|---|---:|
| Healthy RMS | 0.6994 m/s² |
| Faulty RMS | 3.4887 m/s² |
| RMS increase | 4.99× |

The simulation returned to healthy operating conditions following the completion of all four
fault scenarios.