
function CircularGauge({ title, value, unit, max, decimals = 0 }) {
  const safeValue = Number.isFinite(Number(value)) ? Number(value) : 0
  const percentage = Math.max(0, Math.min(safeValue / max, 1))

  // Needle moves from lower-left → top → lower-right
  const angle = -135 + percentage * 270

  const polar = (radius, degrees) => {
    const radians = degrees * Math.PI / 180

    return {
      x: 120 + radius * Math.cos(radians),
      y: 120 + radius * Math.sin(radians)
    }
  }

  const start = polar(88, 135)
  const end = polar(88, 405)

  const arcPath = `M ${start.x} ${start.y} A 88 88 0 1 1 ${end.x} ${end.y}`

  return (
    <div className="gauge-card">
      <span className="gauge-title">{title}</span>

      <svg viewBox="0 0 240 240" className="circular-gauge">
        <path d={arcPath} className="gauge-track" />

        {Array.from({ length: 31 }, (_, i) => {
          const tickAngle = 135 + i * 9
          const outer = polar(99, tickAngle)
          const inner = polar(i % 5 === 0 ? 85 : 91, tickAngle)

          return (
            <line
              key={i}
              x1={inner.x}
              y1={inner.y}
              x2={outer.x}
              y2={outer.y}
              className={
                i % 5 === 0
                  ? 'gauge-major-tick'
                  : 'gauge-minor-tick'
              }
            />
          )
        })}

        <path
          d={arcPath}
          className="gauge-active-track"
          pathLength="100"
          strokeDasharray={`${percentage * 100} 100`}
        />

        <g transform={`rotate(${angle}, 120, 120)`}>
          <line
            x1="120"
            y1="120"
            x2="120"
            y2="43"
            className="gauge-needle"
          />
        </g>

        <circle cx="120" cy="120" r="7" className="gauge-hub" />

        <text x="120" y="153" className="gauge-value">
          {safeValue.toFixed(decimals)}
        </text>

        <text x="120" y="174" className="gauge-unit">
          {unit}
        </text>

        <text x="33" y="207" className="gauge-limit">0</text>
        <text x="207" y="207" textAnchor="end" className="gauge-limit">
          {max}
        </text>
      </svg>
    </div>
  )
}

export default CircularGauge
