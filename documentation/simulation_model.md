# Virtual DC Motor Modelling and Simulation

## 1. Overview

This document describes the mathematical modelling and simulation of a 12V brushed DC motor for the Industrial Motor Health Monitoring and Fault Diagnosis System.

The virtual motor model represents four major physical behaviours:

1. Electrical behaviour – Armature current dynamics.
2. Mechanical behaviour – Motor torque and rotational speed.
3. Thermal behaviour – Motor heating and heat dissipation.
4. Vibration behaviour – Mechanical vibration caused by rotor imbalance.

The simulation is developed in Python and uses numerical integration to calculate the motor's behaviour over time.

The purpose of this model is to establish a baseline operating condition and provide a virtual environment for testing different operating loads and fault scenarios before physical hardware implementation.

## 2. Mathematical Models

### 2.1 Electrical Model

The electrical behaviour of the DC motor is represented by:

$$ V = L\frac{di}{dt} + Ri + K_eω $$

Rearranging:

$$ \frac{di}{dt} = (V - Ri - K_eω) / L $$

Where:

- V = Supply voltage (V)
- L = Armature inductance (H)
- R = Armature resistance (Ω)
- i = Armature current (A)
- Ke = Back EMF constant
- ω = Angular velocity (rad/s)

The back EMF increases with motor speed and opposes the applied
supply voltage.

### 2.2 Mechanical Model

The mechanical behaviour is represented by Newton's rotational
equation of motion:

$$ J\frac{dω}{dt} = K_{t} i - Bω - T_{load} $$

Rearranging:

$$ \frac{dω}{dt} = \frac{K_{t} i - Bω - T_{load}}{J} $$

Where:

- J = Rotor moment of inertia (kg m²)
- Kt = Torque constant (Nm/A)
- i = Armature current (A)
- B = Friction coefficient
- ω = Angular velocity (rad/s)
- Tload = External mechanical load torque (Nm)

The motor's rotational speed depends on the generated electromagnetic
torque, friction and external mechanical load.

### 2.3 Thermal Model

Motor heating is represented using a simplified lumped thermal model:

$$ C_{th}\frac{dT}{dt} = \frac{I²R - (T - T_{amb})}{R_{th}} $$

Rearranging:

$$ \frac{dT}{dt} = \frac{[I²R - (T - T_{amb})]/R_{th}}{C_{th}} $$

Where:

- $C_{th}$ = Thermal capacitance (J/°C)
- T = Motor temperature (°C)
- Tamb = Ambient temperature (°C)
- $R_{th}$ = Thermal resistance (°C/W)
- I²R = Resistive heat generation (W)

This model represents the balance between resistive heat generation
and heat dissipation to the surroundings.

### 2.4 Vibration Model

Rotor imbalance produces a periodic centrifugal force:

$$ F_{imbalance} = m_e r ω² sin(θ) $$

The resulting acceleration is:

$$ a(t) = \frac{Fimbalance}{Meffective} $$

Rotor angular position is updated using:

$$ θ_{new} = θ_{old} + ωΔt $$

Where:

- $m_e$ = Eccentric mass (kg)
- r = Eccentricity radius (m)
- ω = Angular velocity (rad/s)
- θ = Rotor angular position (rad)
- $M_{effective}$ = Effective vibrating mass (kg)
- a(t) = Vibration acceleration (m/s²)

This is a simplified single-axis rotor imbalance model.

## 3. Numerical Simulation Method

The motor's differential equations are solved using the Forward Euler numerical integration method.

For a general differential equation:

$$ \frac{dx}{dt} = f(x,t) $$

The Forward Euler update is:

$$ x_{n+1} = x_n + f(x_n,t_n)\Delta t $$

The simulation uses the following configuration:

- Numerical integration method: Forward Euler
- Simulation time step: 0.0001 seconds
- Total simulation duration: 10 seconds
- Total simulation iterations: 100,000

At each iteration, the electrical, mechanical and thermal states are updated. The vibration model then calculates acceleration using the updated motor angular velocity.

The simulation results are stored and visualised using Matplotlib. NumPy is used for numerical analysis of the vibration signal.

## 4. Simulation Parameters

The following illustrative parameters are used in the virtual motor model.

| Parameter | Value | Unit |
|---|---:|---|
| Supply voltage | 12.0 | V |
| Armature resistance | 2.0 | Ω |
| Armature inductance | 0.005 | H |
| Torque constant | 0.05 | Nm/A |
| Back EMF constant | 0.05 | V/(rad/s) |
| Rotor inertia | 0.0001 | kg m² |
| Friction coefficient | 0.0001 | Nm/(rad/s) |
| Ambient temperature | 25.0 | °C |
| Thermal resistance | 2.0 | °C/W |
| Thermal capacitance | 100.0 | J/°C |
| Eccentric mass | 0.001 | kg |
| Eccentricity radius | 0.01 | m |
| Effective vibrating mass | 0.5 | kg |

These parameters are initial simulation assumptions and have not yet been experimentally calibrated against the selected physical motor.

## 5. Simulation and Load Testing Results

The motor was simulated under three different mechanical load conditions.

| Parameter | 0 Nm | 0.01 Nm | 0.03 Nm |
|---|---:|---:|---:|
| Final current (A) | 0.444 | 0.630 | 1.000 |
| Maximum current (A) | 5.527 | 5.543 | 5.576 |
| Final speed (RPM) | 2122.07 | 2051.33 | 1909.86 |
| Final temperature (°C) | 25.067 | 25.107 | 25.227 |
| Peak vibration (m/s²) | 0.9877 | 0.9229 | 0.8000 |
| RMS vibration (m/s²) | 0.6930 | 0.6477 | 0.5614 |

### 5.1 Observations

1. Increasing mechanical load increases the steady-state motor current.
2. Motor speed decreases as mechanical load increases.
3. Motor temperature increases due to higher resistive heating.
4. Vibration amplitude decreases with speed in the current rotor imbalance model because imbalance force is proportional to angular velocity squared.
5. Maximum startup current remains relatively similar across the tested load conditions.

### 5.2 Baseline Operating Condition

The zero-load simulation is selected as the initial reference condition.

- Final current: 0.444 A
- Final speed: 2122.07 RPM
- Final temperature: 25.067 °C
- Peak vibration: 0.9877 m/s²
- RMS vibration: 0.6930 m/s²

## 6. Model Assumptions and Limitations

The current simulation is an initial engineering model and has the following limitations:

1. Motor parameters are illustrative and are not calibrated against the actual RS-555 motor datasheet.
2. The thermal model uses a simplified lumped thermal representation.
3. The vibration model represents single-axis rotor imbalance only.
4. Structural resonance, damping, bearing dynamics and mounting characteristics are not modelled.
5. Sensor noise, measurement errors and ADC quantisation are not currently included.
6. The simulation does not yet model motor driver losses or supply voltage variations.
7. Numerical results have not yet been validated against physical motor measurements.

The model will be refined as physical hardware specifications and experimental measurements become available.

## 7. Conclusion

The virtual DC motor model successfully simulates electrical, mechanical, thermal and simplified vibration behaviour.

Load testing demonstrates the expected interaction between mechanical loading, armature current, rotational speed and temperature.

This model establishes the initial simulation environment for the next development phase: fault injection and simulation-based fault detection testing.