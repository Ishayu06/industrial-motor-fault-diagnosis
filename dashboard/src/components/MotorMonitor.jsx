import MotorControls from './MotorControls'
import { useEffect, useState, useRef } from 'react'

function MotorMonitor( {onInspectFault}) {
  const [telemetry, setTelemetry] = useState(null)
  const [connection, setConnection] = useState('CONNECTING')
  const lastEventId = useRef(0)
  const hasInitializedEvents = useRef(false)
  const [activeAlert, setActiveAlert] = useState(null)
  
  useEffect(() => {
    const ws = new WebSocket('ws://127.0.0.1:8000/ws/telemetry')

    ws.onopen = () => {
      setConnection('CONNECTED')
    }


    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        setTelemetry(data)

        console.log('TELEMETRY EVENTS:', data.events)
        console.log('ACTIVE FAULT:', data.protection)

        const events = data.events || []
        const latestEvent = events[events.length - 1]

        // Initialize event tracking on first message
        if (!hasInitializedEvents.current) {
          hasInitializedEvents.current = true
          lastEventId.current = latestEvent?.id || 0

          // Show existing critical fault if one is latched
          if (data.protection?.fault_latched) {
            const criticalEvent = [...events]
              .reverse()
              .find(item => item.severity === 'CRITICAL')

            if (criticalEvent) {
              setActiveAlert({
                ...criticalEvent,
                receivedAt: Date.now()
              })
            }
          }

          return
        }

        // Clear critical alert after successful reset
        if (!data.protection?.fault_latched) {
          setActiveAlert(previous =>
            previous?.severity === 'CRITICAL' ? null : previous
          )
        }

        // Process only newly received events
        const newEvents = events.filter(
          item => item.id > lastEventId.current
        )

        if (newEvents.length > 0) {
          lastEventId.current = Math.max(
            ...newEvents.map(item => item.id)
          )

          newEvents.forEach(newEvent => {
            if (
              newEvent.severity === 'WARNING' ||
              (
                newEvent.severity === 'CRITICAL' &&
                data.protection?.fault_latched
              )
            ) {
              setActiveAlert(previous => {

                if(previous?.severity==='WARNING'){
                  return previous
                }

                return {
                  ... newEvent,
                  receivedAt : Date.now()
                }
               
              })
            }
          })
        }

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

 
const continueAnalysis = () => {
  if (!activeAlert) return

  
  // If a critical fault has developed, show it after
  // the operator acknowledges the warning.
  if (telemetry?.protection?.fault_latched) {
    const criticalEvent = [...(telemetry.events || [])]
      .reverse()
      .find(item => item.severity === 'CRITICAL')

    if (criticalEvent) {
      setActiveAlert({
        ...criticalEvent,
        receivedAt: Date.now()
      })
      return
    }
  }

  setActiveAlert(null)
}



  const motor = telemetry?.motor
  const protection = telemetry?.protection
  const repairFault = {
  'MECHANICAL IMBALANCE': 'MECHANICAL',
  'OVERLOAD': 'OVERLOAD',
  'STALL': 'STALL',
  'THERMAL': 'THERMAL'
  }[protection?.trip_cause]
  const warningRepairFault = {
  'vibration': 'MECHANICAL',
  'current': 'OVERLOAD',
  'thermal': 'THERMAL',
  'stall': 'STALL'
}[activeAlert?.detector]

const inspectCurrentFault = () => {
  if (!activeAlert) return

  const faultName = {
    'MECHANICAL IMBALANCE': 'MECHANICAL',
    'OVERLOAD': 'OVERLOAD',
    'STALL': 'STALL',
    'THERMAL': 'THERMAL',
    'vibration': 'MECHANICAL',
    'current': 'OVERLOAD',
    'stall': 'STALL',
    'thermal': 'THERMAL'
  }

  onInspectFault({
    ...activeAlert,
    fault_name:
      faultName[protection?.trip_cause] ||
      faultName[activeAlert.detector] ||
      'UNKNOWN',
    trip_cause: protection?.trip_cause || null,
    fault_latched: Boolean(protection?.fault_latched)
  })
}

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

      {activeAlert && (
        <section
          className={`motor-alert ${
            activeAlert.severity === 'CRITICAL'
              ? 'critical-alert'
              : 'warning-alert'
          }`}
        >
          <div className="alert-content">
            <div className="alert-heading">
              {activeAlert.severity === 'CRITICAL'
                ? 'CRITICAL FAULT DETECTED'
                : 'WARNING: ABNORMAL CONDITION'}
            </div>

            <h2>{activeAlert.message}</h2>

            <p>
              Detector: {activeAlert.detector?.toUpperCase() || 'UNKNOWN'}
              {' | '}
              Simulation time: {activeAlert.time_s}s
            </p>
          </div>

          <div className="alert-actions">
            {activeAlert.severity === 'WARNING' && (
              <button
                onClick={continueAnalysis}
              >
                CONTINUE ANALYSIS
              </button>
            )}

            <button onClick={inspectCurrentFault}>
              INSPECT FAULT →
            </button>
          </div>
          
        </section>
        
      )}

              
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

        <MotorControls telemetry = {telemetry} />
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
