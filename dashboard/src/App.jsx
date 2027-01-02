import { useState } from 'react'
import './App.css'
import MotorMonitor from './components/MotorMonitor'
import MotorControls from './components/MotorControls'
import FaultDiagnostics from './components/FaultDiagnostics'
import WelcomeScreen from './components/WelcomeScreen'


function App(){
  const [activePage, setActivePage] = useState('Dashboard')
  const [selectedFault, setSelectedFault] = useState(null)
  const [selectedMode, setSelectedMode] = useState(null)
  const [isTransitioning, setIsTransitioning] = useState(false)

  function inspectFault(fault) {
  setSelectedFault(fault)
  setActivePage('Fault Diagnostics')
}

function handleModeSelect(mode) {
  setIsTransitioning(true)

  setTimeout(() => {
    setSelectedMode(mode)
    setIsTransitioning(false)
  }, 550)
}
if (selectedMode === null) {
  return <WelcomeScreen onSelectMode={handleModeSelect} />
}

if (selectedMode === 'HARDWARE') {
  return (
    <div 
    className={`welcome-screen ${isTransitioning ? 'welcome-exit' : ''}`}>
      <div className="welcome-content">
        <div className="welcome-brand">
          <div className="welcome-brand-icon">M</div>
          <span>MOTRIX / INDUSTRIAL SYSTEMS</span>
        </div>

        <div className="welcome-heading">
          <span className="welcome-eyebrow">HARDWARE TEST ENVIRONMENT</span>
          <h1>Hardware Mode <span>Under Maintenance</span></h1>
          <p>
            Physical motor integration and STM32 communication
            are currently under development.
          </p>
          <button
            className="mode-card"
            onClick={() => setSelectedMode(null)}
          >
            ← BACK TO MODE SELECTION
          </button>
        </div>
      </div>
    </div>
  )
}
  return(
    <div className="dashboard dashboard-enter">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">M</div>
          <div>
            <h2> MOTRIX </h2>
            <span> INDUSTRIAL SYSTEMS </span>
          </div>
        </div>

        <div className="nav-label"> MAIN MENU</div>

        <nav>
          {[
            'Dashboard',
            'Motor Monitor',
            'Live Analytics',
            'Fault Diagnostics',
            'Event Logs'
          ].map((page) => (
            <div
              key={page}
              className={`nav-item ${activePage === page ? 'active' : ''}`}
              onClick={() => setActivePage(page)}
            >
              {page === 'Dashboard' && '◈ '}
              {page === 'Motor Monitor' && '◉ '}
              {page === 'Live Analytics' && '⌁ '}
              {page === 'Fault Diagnostics' && '⚠ '}
              {page === 'Event Logs' && '▤ '}
              {page}
            </div>
          ))}
        </nav>
        
        <button
            className="home-button"
            onClick={() => setSelectedMode(null)}
          >
            <span>⌂</span>
            RETURN TO HOME
          </button>
        <div className="sidebar-bottom">
          <div className="connection-dot" />
          <span>BACKEND CONNECTION</span>
          <strong>CONNECTING...</strong>
        </div>
      </aside>

      <main className="main-content">
        {activePage === 'Motor Monitor' && (
            <MotorMonitor onInspectFault={inspectFault} />
          )}

        <div hidden={activePage !== 'Fault Diagnostics'}>
          <FaultDiagnostics selectedFault={selectedFault} />
        </div>
        {!['Dashboard', 'Motor Monitor', 'Fault Diagnostics'].includes(activePage) && (
          <section className="page-placeholder">
            <span className="eyebrow">MOTRIX/{activePage.toUpperCase()}</span>
            <h1>{activePage}</h1>
            <p>
              {activePage === 'Motor Monitor' && 
              'Detailed motor parameters, operating conditions and live status.'}

              {activePage === 'Live Analytics' &&
              'Real-time performance graphs and historical telemetry analysis.'}

              {activePage === 'Fault Diagnostics' &&
              'Fault Injection, detection, repair and protection monitoring.'}

              {activePage === 'Event Logs' &&
               'Chronological records of motor activity and system events'}
            </p>
            <div className="coming-soon">MODULE INITIALISING</div>
          </section>
        )}
        {activePage === 'Dashboard' && (
          <>
        
        <header className="topbar">
          <div>
            <div className="eyebrow">INDUSTRIAL MONITORING / OVERVIEW</div>
            <h1>Motor Dashboard</h1>
          </div>

          <div className="topbar-right">
            <div className="mode-pill">VIRTUAL MODE</div>
            <div className="system-status">
              <span className="status-dot" />
              SYSTEM INITIALISING 
            </div>
          </div>
        </header>

        <section className="metrics-grid">

          <div className="metric-card">
            <span className="metric-label">MOTOR SPEED</span>
            <div className="metric-value">---</div>
            <span className="metric-unit">RPM</span>
            <div className="metric-footer">Awaiting telemetry</div>
          </div>

          <div className="metric-card">
            <span className="metric-label">CURRENT DRAW</span>
            <div className="metric-value">---</div>
            <div className="metric-unit">AMPERE</div>
            <div className="metric-footer">Awaiting telemetry</div>
          </div>

          <div className="metric-card">
            <span className="metric-label">TEMPERATURE</span>
            <div className="metric-value">---</div>
            <div className="metric-unit">°C</div>
            <div className="metric-footer">Awaiting telemetry</div>
          </div>

          <div className="metric-card">
            <span className="metric-label">VIBRATION RMS</span>
            <div className="metric-value">---</div>
            <span className="metric-unit">M/S²</span>
            <div className="metric-footer">Awaiting telemetry</div>
          </div>

        </section>

         <section className="content-grid">

          <div className="panel motor-panel">
            <div className="panel-header">
              <div>
                <span className="eyebrow">MACHINE VISUALISATION</span>
                <h2>Motor Overview</h2>
              </div>
              <span className="live-tag">3D MODEL / PREVIEW</span>
            </div>

            <div className="motor-stage">
              <div className="motor-placeholder">
                <div className="motor-ring">
                  <div className="motor-core">M</div>
                </div>
                <div className="motor-shaft" />
              </div>
              <div className="motor-caption">
                <span>DC MOTOR / RS-555 MODEL</span>
                <span>3D VISUALISATION PENDING</span>
              </div>
            </div>

            <div className="motor-info">
              <div>
                <span>MOTOR STATUS</span>
                <strong className="muted">AWAITING DATA</strong>
              </div>
              <div>
                <span>LOAD TORQUE</span>
                <strong>--- Nm</strong>
              </div>
              <div>
                <span>FAULT STATE</span>
                <strong className="green-text">NO DATA</strong>
              </div>
            </div>
          </div>

          <div className="panel control-panel">
            <div className="panel-header">
              <div>
                <span className="eyebrow">OPERATOR INTERFACE</span>
                <h2>Motor Controls</h2>
              </div>
              <span className="lock-icon">⌑</span>
            </div>

            <div className="control-notice">
              Commands are sent directly to the virtual motor engine.
            </div>

            <MotorControls />

            <label className="control-label fault-label">FAULT INJECTION</label>
            <button className="fault-button" disabled>
              SELECT FAULT  ＋
            </button>
          </div>

        </section>

        <section className="bottom-grid">

          <div className="panel chart-panel">
            <div className="panel-header">
              <div>
                <span className="eyebrow">REAL-TIME PERFORMANCE</span>
                <h2>Telemetry Trends</h2>
              </div>
              <span className="live-tag">LIVE DATA PENDING</span>
            </div>

            <div className="empty-chart">
              <div className="chart-line">Waiting for telemetry stream...</div>
              <span>Performance graphs will appear here once connected.</span>
            </div>
          </div>

          <div className="panel alerts-panel">
            <div className="panel-header">
              <div>
                <span className="eyebrow">SYSTEM EVENTS</span>
                <h2>Recent Alerts</h2>
              </div>
              <span className="alert-count">00</span>
            </div>

            <div className="empty-alerts">
              <span className="alert-symbol">◈</span>
              <strong>No events received</strong>
              <span>System alerts will appear here.</span>
            </div>
          </div>

        </section>

        <footer>
          <span>MOTRIX INDUSTRIAL MONITORING SYSTEM</span>
          <span>VIRTUAL ENGINE / DEVELOPMENT BUILD 01</span>
        </footer>
        </>
        )}

      </main>
    </div>
  )
}
export default App