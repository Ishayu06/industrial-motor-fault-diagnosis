import CircularGauge from './CircularGauge'
import { useEffect, useState, useRef } from 'react'

function FaultDiagnostics({selectedFault}) {
  const [telemetry, setTelemetry] = useState(null)
  const [connection, setConnection] = useState('CONNECTING')
  // Recovery workflow state
  const [recoveryLoading, setRecoveryLoading] = useState(false)
  const [recoveryMessage, setRecoveryMessage] = useState('')
  const [recoveryStatus, setRecoveryStatus] = useState('IDLE')

  // Prevent duplicate automatic critical recovery
  const recoveryInProgress = useRef(false)
  const lastCriticalRecoveryId = useRef(null)

  useEffect(() => {
    const ws = new WebSocket('ws://127.0.0.1:8000/ws/telemetry')

    ws.onopen = () => setConnection('CONNECTED')

    ws.onmessage = (event) => {
      try {
        setTelemetry(JSON.parse(event.data))
      } catch (error) {
        console.error('Invalid telemetry:', error)
      }
    }

    ws.onerror = () => setConnection('ERROR')
    ws.onclose = () => setConnection('DISCONNECTED')

    return () => ws.close()
  }, [])

const sendRecoveryCommand = async (url, body = null) => {
  const options = {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    }
  }

  if (body) {
    options.body = JSON.stringify(body)
  }

  const response = await fetch(
    `http://127.0.0.1:8000${url}`,
    options
  )

  const result = await response.json()

  if (!response.ok || result.success === false) {
    throw new Error(result.message || 'Recovery command failed')
  }

  return result
}

const getMotorStatus = async () => {
  const response = await fetch('http://127.0.0.1:8000/motor/status')

  if (!response.ok) {
    throw new Error('Unable to read motor status')
  }

  return response.json()
}

const waitForMotorStopped = async (timeout = 15000) => {
  const startTime = Date.now()

  while (Date.now() - startTime < timeout) {
    const data = await getMotorStatus()

    if (
      Math.abs(data.motor?.rpm || 0) < 1 &&
      Math.abs(data.motor?.current_a || 0) < 0.1
    ) {
      return data
    }

    await new Promise(resolve => setTimeout(resolve, 200))
  }

  throw new Error('Motor did not reach a safe stopped condition')
}

const waitForSafeConditions = async (timeout = 120000) => {
  const startTime = Date.now()

  while (Date.now() - startTime < timeout) {
    const data = await getMotorStatus()
    const motor = data.motor

    if (
      Math.abs(motor?.rpm || 0) < 1 &&
      Math.abs(motor?.current_a || 0) < 0.1 &&
      (motor?.vibration_rms || 0) < 1.5 &&
      (motor?.temperature_c || 0) < 70
    ) {
      return data
    }

    setRecoveryMessage('Waiting for safe motor conditions...')

    await new Promise(resolve => setTimeout(resolve, 200))
  }

  throw new Error('Motor did not reach safe reset conditions')
}

const recoverFault = async (faultName, isCritical) => {
  if (recoveryInProgress.current || !faultName) return

  recoveryInProgress.current = true
  setRecoveryLoading(true)
  setRecoveryStatus('IN PROGRESS')

  try {
    setRecoveryMessage('Checking motor condition...')

    let status = await getMotorStatus()

    if (status.motor?.status === 'RUNNING') {
      setRecoveryMessage('Stopping motor safely...')
      await sendRecoveryCommand('/motor/stop')
    }

    await waitForMotorStopped()

    if (faultName === 'OVERLOAD' || faultName === 'STALL') {
      setRecoveryMessage('Reducing mechanical load...')

      await sendRecoveryCommand('/motor/load', {
        load_torque: 0
      })
    }

    setRecoveryMessage(`Repairing ${faultName} fault...`)

    await sendRecoveryCommand('/motor/repair', {
      fault_name: faultName
    })

    setRecoveryMessage('Verifying motor safety...')

    await waitForSafeConditions()

    if (isCritical) {
      setRecoveryMessage('Resetting protection system...')

      await sendRecoveryCommand('/motor/reset')

      setRecoveryMessage('Verifying READY state...')

      const finalStatus = await getMotorStatus()

      if (
        finalStatus.motor?.status !== 'READY' ||
        finalStatus.protection?.fault_latched
      ) {
        throw new Error('Protection reset or READY verification failed')
      }
    } else {
      setRecoveryMessage('Warning repaired. Motor remains stopped.')
    }

    setRecoveryStatus('SUCCESS')

    setRecoveryMessage(
      isCritical
        ? 'Critical fault repaired. Protection reset. Motor READY for manual restart.'
        : 'Warning fault repaired. Safety conditions verified. Motor stopped and ready for operator action.'
    )

  } catch (error) {
    setRecoveryStatus('FAILED')
    setRecoveryMessage(`Recovery failed: ${error.message}`)
  } finally {
    recoveryInProgress.current = false
    setRecoveryLoading(false)
  }
}    

useEffect(() => {
  if (
    !telemetry?.protection?.fault_latched ||
    !telemetry?.protection?.trip_cause
  ) {
    return
  }

  const faultName = {
    'MECHANICAL IMBALANCE': 'MECHANICAL',
    'OVERLOAD': 'OVERLOAD',
    'STALL': 'STALL',
    'THERMAL': 'THERMAL'
  }[telemetry.protection.trip_cause]

  const criticalEvent = [...(telemetry.events || [])]
    .reverse()
    .find(event => event.severity === 'CRITICAL')

  if (!faultName || !criticalEvent) return

  if (lastCriticalRecoveryId.current === criticalEvent.id) return

  lastCriticalRecoveryId.current = criticalEvent.id

  recoverFault(faultName, true)

}, [telemetry])

const faultItems = [
  {
    name: 'MECHANICAL IMBALANCE',
    detector: telemetry?.detectors?.vibration ?? 'WAITING',
    injected: telemetry?.faults?.injected?.includes('MECHANICAL') ?? false
  },
  {
    name: 'THERMAL FAULT',
    detector: telemetry?.detectors?.thermal ?? 'WAITING',
    injected: telemetry?.faults?.injected?.includes('THERMAL') ?? false
  },
  {
    name: 'MOTOR STALL',
    detector: telemetry?.detectors?.stall ?? 'WAITING',
    injected: telemetry?.faults?.injected?.includes('STALL') ?? false
  },
  {
    name: 'CURRENT OVERLOAD',
    detector: telemetry?.detectors?.current ?? 'WAITING',
    injected: telemetry?.faults?.injected?.includes('OVERLOAD') ?? false
  }
]

return (
  <div className="fault-diagnostics-page">
    <header className="topbar">
      <div>
        <div className="eyebrow">MOTRIX / PROTECTION SYSTEM</div>
        <h1>Fault Diagnostics</h1>
      </div>

      <div className="system-status">
        <span className="status-dot" />
        {connection}
      </div>
    </header>

    <section className="panel">
      <div className="panel-header">
        <div>
          <span className="eyebrow">FAULT MONITORING</span>
          <h2>Active Fault Status</h2>
        </div>
      </div>

      <div className="motor-info">
        <div>
          <span>PROTECTION LATCH</span>
          <strong className={
            telemetry?.protection?.fault_latched
              ? 'red-text'
              : 'green-text'
          }>
            {telemetry?.protection?.fault_latched ? 'ACTIVE' : 'CLEAR'}
          </strong>
        </div>

        <div>
          <span>TRIP CAUSE</span>
          <strong>
            {telemetry?.protection?.trip_cause || 'NONE'}
          </strong>
        </div>

        <div>
          <span>MOTOR STATUS</span>
          <strong>{telemetry?.motor?.status || 'WAITING'}</strong>
        </div>
      </div>
    </section>

<section className="panel selected-fault-panel">
  <div className="panel-header">
    <div>
      <span className="eyebrow">OPERATOR / FAULT INVESTIGATION</span>
      <h2>Selected Fault</h2>
    </div>

    <span className={
      selectedFault?.severity === 'CRITICAL'
        ? 'alert-count'
        : 'live-tag'
    }>
      {selectedFault?.severity || 'NO FAULT SELECTED'}
    </span>
  </div>

  {selectedFault ? (
    <>
      <div className="diagnostic-overview">
        <div>
          <span>IDENTIFIED FAULT</span>
          <strong>{selectedFault.fault_name}</strong>
        </div>

        <div>
          <span>DETECTOR</span>
          <strong>{selectedFault.detector?.toUpperCase() || '---'}</strong>
        </div>

        <div>
          <span>EVENT ID</span>
          <strong>#{selectedFault.id ?? '---'}</strong>
        </div>

        <div>
          <span>PROTECTION STATE</span>
          <strong className={
            telemetry?.protection?.fault_latched
              ? 'red-text'
              : 'green-text'
          }>
            {telemetry?.protection?.fault_latched ? 'TRIPPED' : 'NOT TRIPPED'}
          </strong>
        </div>
      </div>

      <div className="diagnostic-event">
        <p>{selectedFault.message}</p>
        <p>Simulation time: {selectedFault.time_s ?? '---'} s</p>
      </div>
    </>
  ) : (
    <p>
      No fault selected. Fault events will still be monitored below.
      Select INSPECT FAULT from Motor Monitor to investigate a specific event.
    </p>
  )}
</section>

{(
  selectedFault?.severity === 'WARNING' ||
  recoveryStatus !== 'IDLE' ||
  telemetry?.protection?.fault_latched
) && (
  <section className="panel recovery-panel">

    <div className="panel-header">
      <div>
        <span className="eyebrow">MOTOR PROTECTION / RECOVERY</span>
        <h2>Fault Recovery</h2>
      </div>

      <span className={
        recoveryStatus === 'SUCCESS'
          ? 'green-text'
          : recoveryStatus === 'FAILED'
            ? 'red-text'
            : 'warning-text'
      }>
        {recoveryStatus}
      </span>
    </div>

    {selectedFault?.severity === 'WARNING' && (
      <div className="recovery-controls">
        <p>
          Warning detected. Operator intervention is required
          before the repair sequence can begin.
        </p>

        <button
          disabled={
            recoveryLoading ||
            telemetry?.protection?.fault_latched ||
            !selectedFault?.fault_name ||
            selectedFault.fault_name === 'UNKNOWN'
          }
          onClick={() =>
            recoverFault(selectedFault.fault_name, false)
          }
        >
          {recoveryLoading ? 'REPAIR IN PROGRESS...' : 'INITIATE REPAIR'}
        </button>
      </div>
    )}

    {recoveryMessage && (
      <div className="recovery-message">
        {recoveryMessage}
      </div>
    )}

    {telemetry?.protection?.fault_latched && (
      <p>
        Critical protection trip detected. Automatic recovery is enabled.
      </p>
    )}

  </section>
)}

<section className="panel fault-tracking-panel">

  <div className="panel-header">
    <div>
      <span className="eyebrow">PROTECTION MONITORING</span>
      <h2>Fault Detection Matrix</h2>
    </div>
    <span className="live-tag">4 FAULT CHANNELS</span>
  </div>

  <div className="fault-tracking-grid">

    {faultItems.map((fault) => (
      <div className="fault-state-card" key={fault.name}>

        <span className="fault-state-name">
          {fault.name}
        </span>

        <div className="fault-state-row">
          <span>DETECTOR STATUS</span>

          <strong className={
            fault.detector === 'NORMAL'
              ? 'green-text'
              : fault.detector === 'WAITING'
                ? 'muted'
                : 'warning-text'
          }>
            {fault.detector}
          </strong>
        </div>

        <div className="fault-state-row">
          <span>FAULT INJECTION</span>

          <strong className={
            fault.injected ? 'warning-text' : 'green-text'
          }>
            {fault.injected ? 'ACTIVE' : 'INACTIVE'}
          </strong>
        </div>

      </div>
    ))}

  </div>
</section>

<section className="panel telemetry panel">
  <div className="panel-header">
    <div>
      <span className="eyebrow">LIVE TELEMETRY</span>
      <h2> Machine health & Live Telemetry </h2>
    </div>
  </div>

  <div className="diagnostic-grid">

  {/* MOTOR SPEED */}
  <CircularGauge
    title="MOTOR SPEED"
    value={telemetry?.motor?.rpm ?? 0}
    unit="RPM"
    max={3000}
  />

  {/* CURRENT DRAW */}
  <CircularGauge
    title="CURRENT DRAW"
    value={telemetry?.motor?.current_a ?? 0}
    unit="AMPERE"
    max={6}
    decimals={2}
  />

  {/* TEMPERATURE */}
  <CircularGauge
    title="TEMPERATURE"
    value={telemetry?.motor?.temperature_c ?? 0}
    unit="°C"
    max={120}
    decimals={1}
  />

  {/* VIBRATION */}
  <CircularGauge
    title="VIBRATION RMS"
    value={telemetry?.motor?.vibration_rms ?? 0}
    unit="m/s²"
    max={5}
    decimals={2}
  />

  {/* LOAD TORQUE */}
  <div className="reading-card">
    <span className="reading-label">LOAD TORQUE</span>
    <div className="odometer">
      <strong>{telemetry?.motor?.load_torque_nm ?? '----'}</strong>
      <small>Nm</small>
    </div>
  </div>

  {/* SIMULATION TIME */}
  <div className="reading-card">
    <span className="reading-label">SIMULATION TIME</span>
    <div className="odometer">
      <strong>{telemetry?.simulation_time_s ?? '----'}</strong>
      <small>SEC</small>
    </div>
  </div>

</div>
</section>

    <section className="panel">
      <div className="panel-header">
        <div>
          <span className="eyebrow">SYSTEM HISTORY</span>
          <h2>Fault Event Log</h2>
        </div>
      </div>

      {(telemetry?.events || []).length === 0 ? (
        <p>No fault events recorded.</p>
      ) : (
        [...telemetry.events].reverse().map(event => (
          <div className="motor-info" key={event.id}>
            <div>
              <span>EVENT #{event.id}</span>
              <strong>{event.message}</strong>
            </div>

            <div>
              <span>SEVERITY</span>
              <strong className={
                event.severity === 'CRITICAL'
                  ? 'red-text'
                  : event.severity === 'WARNING'
                    ? 'warning-text'
                    : 'green-text'
              }>
                {event.severity}
              </strong>
            </div>

            <div>
              <span>TIME</span>
              <strong>{event.time_s}s</strong>
            </div>
          </div>
        ))
      )}
    </section>
  </div>
)
}


export default FaultDiagnostics
