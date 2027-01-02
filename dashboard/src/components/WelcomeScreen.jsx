import './WelcomeScreen.css'

import { useRef } from 'react'
import './WelcomeScreen.css'

function WelcomeScreen({ onSelectMode,isTransitioning }) {

    const backgroundRef = useRef(null)

const handleMouseMove = (event) => {
  const { clientX, clientY } = event

  const x = (clientX / window.innerWidth - 0.5) * 2
  const y = (clientY / window.innerHeight - 0.5) * 2

  if (backgroundRef.current) {
    backgroundRef.current.style.setProperty('--mouse-x', `${x}`)
    backgroundRef.current.style.setProperty('--mouse-y', `${y}`)
  }
}
  return (
    <div
  className={`welcome-screen ${isTransitioning ? 'welcome-exit' : ''}`}
  onMouseMove={handleMouseMove}
  ref={backgroundRef}
>

      {/* ANIMATED ENGINEERING BACKGROUND */}

      <div className="welcome-background">
        <div className="ambient-glow glow-one" />
        <div className="ambient-glow glow-two" />

        <div className="engineering-grid" />

        <div className="tech-element tech-motor">
          ⚙
        </div>

        <div className="tech-element tech-circuit">
          ⌁
        </div>

        <div className="tech-element tech-sensor">
          ◉
        </div>

        <div className="tech-element tech-gear">
          ✧
        </div>

        <div className="tech-line line-one" />
        <div className="tech-line line-two" />
      </div>

      <div className="transition-overlay">
        <div className="transition-scanline" />
        <div className="transition-core" />
        <div className="transition-flash" />
        </div>

      {/* MAIN CONTENT */}

      <main className="welcome-content">

        <div className="welcome-brand">
          <div className="welcome-brand-icon">M</div>
          <span>MOTRIX <span className="brand-divider">/</span> INDUSTRIAL SYSTEMS</span>
        </div>

        <div className="welcome-heading">
          <span className="welcome-eyebrow">
            INDUSTRIAL MONITORING PLATFORM
          </span>

          <h1>
            Welcome to <span>MOTRIX</span>
          </h1>

          <p>
            Intelligent motor monitoring.
            <br />
            Real-time fault detection. Precision control.
          </p>
        </div>

        <div className="mode-heading">
          <span>SELECT OPERATING ENVIRONMENT</span>
          <div />
        </div>

        {/* MODE SELECTION */}

        <div className="mode-selection">

          <button
            className="mode-card virtual-mode"
            onClick={() => onSelectMode('VIRTUAL')}
          >
            <div className="mode-card-top">
              <span className="mode-index">01 / SIMULATION</span>
              <span className="mode-arrow">↗</span>
            </div>

            <div className="mode-icon">
              ◈
            </div>

            <h2>Virtual Motor Mode</h2>

            <p>
              Explore the simulated industrial motor environment
              with real-time telemetry, fault injection and
              protection monitoring.
            </p>

            <div className="mode-card-footer">
              <span className="mode-available">
                <i />
                SYSTEM AVAILABLE
              </span>
              <span>ENTER ENVIRONMENT →</span>
            </div>
          </button>

          <button
            className="mode-card hardware-mode"
            onClick={() => onSelectMode('HARDWARE')}
          >
            <div className="mode-card-top">
              <span className="mode-index">02 / PHYSICAL SYSTEM</span>
              <span className="mode-arrow">↗</span>
            </div>

            <div className="mode-icon">
              ⌘
            </div>

            <h2>Hardware Test Mode</h2>

            <p>
              Connect to the physical motor control system
              and explore real-world sensor measurements
              and embedded protection.
            </p>

            <div className="mode-card-footer">
              <span className="mode-maintenance">
                <i />
                UNDER MAINTENANCE
              </span>
              <span>COMING SOON</span>
            </div>
          </button>

        </div>

        <footer className="welcome-footer">
          <span>MOTRIX INDUSTRIAL MONITORING SYSTEM</span>
          <span>ENGINEERING BUILD / 01.2027</span>
        </footer>

      </main>
    </div>
  )
}

export default WelcomeScreen
