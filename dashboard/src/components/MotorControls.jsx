
import { useState } from 'react'

function MotorControls({telemetry}) {

  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [load, setLoad] = useState(0)
  const [selectedFault, setSelectedFault] = useState('MECHANICAL')
  const faultLatched = telemetry?.protection?.fault_latched
  const tripCause = telemetry?.protection?.trip_cause

  const repairFault = {
  'MECHANICAL IMBALANCE': 'MECHANICAL',
  'OVERLOAD': 'OVERLOAD',
  'STALL': 'STALL',
  'THERMAL': 'THERMAL'
  }[tripCause]

  async function sendCommand(command) {
    setLoading(true)
    setMessage('Sending command...')

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/motor/${command}`,
        { method: 'POST' }
      )

      const result = await response.json()

      if (!response.ok || result.success === false) {
        throw new Error(result.message || 'Command failed')
      }

      setMessage(
        command === 'start'
          ? 'START command accepted.'
          : 'STOP command accepted.'
      )

    } catch (error) {
      setMessage(`Error: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  async function applyLoad() {
    setLoading(true)
    setMessage('Updating Mechanical Load...')

    try{
      const response = await fetch(
        'http://127.0.0.1:8000/motor/load',
        {
          method : 'POST',
          headers : {
            'Content-Type' : 'application/json'
          },
          body : JSON.stringify({
            load_torque : load
          })
        }
      )

      const result = await response.json()

      if(!response.ok || result.success === false){
        throw new Error(result.message || 'Load update failed')
      }

      setMessage(`Mechanical load set to ${load.toFixed(3)} Nm`)

    } catch (error) {
      setMessage(`Error : ${error.message}`)
    } finally{
      setLoading(false)
    }
  }


  async function injectFault() {
    setLoading(true)
    setMessage(`Injecting ${selectedFault} fault...`)

    try {
      const response = await fetch(
        'http://127.0.0.1:8000/motor/fault',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            fault_name: selectedFault
          })
        }
      )

      const result = await response.json()

      if (!response.ok || result.success === false) {
        throw new Error(result.message || 'Fault injection failed')
      }

      setMessage(`${selectedFault} fault injected successfully.`)

    } catch (error) {
      setMessage(`Error: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }


  return (
    <div className="motor-controls">

      <div className="control-buttons">
        <button
          className="start-button"
          disabled={loading}
          onClick={() => sendCommand('start')}
        >
          START MOTOR
        </button>

        <button
          className="stop-button"
          disabled={loading}
          onClick={() => sendCommand('stop')}
        >
          STOP MOTOR
        </button>
      </div>

      <div className="control-divider" /> 
      <label className="control-label">
        MECHANICAL LOAD
      </label>

      <div className="load-value">
        {load.toFixed(3)} <span>Nm</span>
      </div>

      <input
        type = "range"
        min = "0"
        max = "0.05"
        step = "0.001"
        value = {load}
        onChange={(event) => setLoad(Number(event.target.value))}
        disabled = {loading}
      />

      <button
        className="fault-button"
        onClick={applyLoad}
        disabled = {loading}
      >
        APPLY LOAD
      </button>


      <div className="control-divider" />

      <label className="control-label">
        FAULT INJECTION
      </label>

      <select
        value={selectedFault}
        onChange={(event) => setSelectedFault(event.target.value)}
        disabled={loading}
      >
        <option value="MECHANICAL">Mechanical Imbalance</option>
        <option value="OVERLOAD">Current Overload</option>
        <option value="THERMAL">Thermal Fault</option>
        <option value="STALL">Motor Stall</option>
      </select>

      <button
        className="fault-button"
        onClick={injectFault}
        disabled={loading}
      >
        INJECT FAULT ＋
      </button>


      <p className="control-feedback">{message}</p>

    </div>
  )
}

export default MotorControls
