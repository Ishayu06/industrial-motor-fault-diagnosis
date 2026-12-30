import MotorControls from './MotorControls'
import { useEffect, useState } from 'react'

function MotorMonitor() {
  const [telemetry, setTelemetry] = useState(null)
  const [connection, setConnection] = useState('CONNECTING')

  useEffect(() => {
    const ws = new WebSocket('ws://127.0.0.1:8000/ws/telemetry')

    ws.onopen = () => {
      setConnection('CONNECTED')
    }

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        setTelemetry(data)
      } catch (error) {
        console.error('Invalid telemetry data:', error)
      }
    }

    ws.onerror = () => {
      setConnection('ERROR')
    }

    ws.onclose = () => {
      setConnection('DISCONNECTED')
    }

    return () => {
      ws.close()
    }
  }, [])

  const motor = telemetry?.motor
  const protection = telemetry?.protection

  const format = (value, digits = 2) =>
    value !== undefined && value !== null
      ? Number(value).toFixed(digits)
      : '---'

  return (
    <div className="motor-monitor-page">

      <header className="topbar">
        <div>
          <div className="eyebrow">MOTRIX / MOTOR MONITORING</div>
          <h1>Motor Monitor</h1>
        </div>

        <div className="topbar-right">
          <div className="mode-pill">
            {telemetry?.source || 'VIRTUAL MODE'}
          </div>

          <div className="system-status">
            <span className="status-dot" />
            {connection}
          </div>
        </div>
      </header>

      <section className="metrics-grid">

        <div className="metric-card">
          <span className="metric-label">MOTOR SPEED</span>
          <div className="metric-value">
            {format(motor?.rpm)}
          </div>
          <span className="metric-unit">RPM</span>
        </div>

        <div className="metric-card">
          <span className="metric-label">CURRENT DRAW</span>
          <div className="metric-value">
            {format(motor?.current_a, 3)}
          </div>
          <span className="metric-unit">AMPERE</span>
        </div>

        <div className="metric-card">
          <span className="metric-label">TEMPERATURE</span>
          <div className="metric-value">
            {format(motor?.temperature_c)}
          </div>
          <span className="metric-unit">°C</span>
        </div>

        <div className="metric-card">
          <span className="metric-label">VIBRATION RMS</span>
          <div className="metric-value">
            {format(motor?.vibration_rms, 3)}
          </div>
          <span className="metric-unit">M/S²</span>
        </div>

      </section>

      <section className="content-grid">

        <div className="panel">
          <div className="panel-header">
            <div>
              <span className="eyebrow">OPERATING CONDITIONS</span>
              <h2>Motor State</h2>
            </div>
          </div>

          <div className="motor-info">
            <div>
              <span>MOTOR STATUS</span>
              <strong>{motor?.status || 'WAITING'}</strong>
            </div>

            <div>
              <span>LOAD TORQUE</span>
              <strong>{format(motor?.load_torque_nm, 3)} Nm</strong>
            </div>

            <div>
              <span>SIMULATION TIME</span>
              <strong>{format(telemetry?.simulation_time_s)} s</strong>
            </div>
          </div>
        </div>

        <div className="panel">
          <div className="panel-header">
            <div>
              <span className="eyebrow">PROTECTION SYSTEM</span>
              <h2>Fault Status</h2>
            </div>
          </div>

          <div className="motor-info">
            <div>
              <span>FAULT LATCH</span>
              <strong className={protection?.fault_latched ? 'red-text' : 'green-text'}>
                {protection?.fault_latched ? 'ACTIVE' : 'CLEAR'}
              </strong>
            </div>

            <div>
              <span>TRIP CAUSE</span>
              <strong>{protection?.trip_cause || 'NONE'}</strong>
            </div>
          </div>
        </div>

      </section>


        <div className="panel control-panel">
        <div className="panel-header">
            <div>
            <span className="eyebrow">OPERATOR INTERFACE</span>
            <h2>Motor Controls</h2>
            </div>
        </div>

        <MotorControls />
        </div>


      <div className="panel telemetry-status">
        <span className="eyebrow">DATA STREAM</span>
        <h2>
          {connection === 'CONNECTED'
            ? 'Receiving live motor telemetry'
            : 'Waiting for backend connection'}
        </h2>
        <p>
          Data source: {telemetry?.source || 'Not available'}
        </p>
      </div>

    </div>

            
  )
}

export default MotorMonitor
