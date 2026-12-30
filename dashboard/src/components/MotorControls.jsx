
import { useState } from 'react'

function MotorControls() {
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')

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

      <p className="control-feedback">{message}</p>

    </div>
  )
}

export default MotorControls
