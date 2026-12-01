// frontend/src/components/Steps.jsx: the turn-by-turn list for one leg.
//
// STATUS: BUILT (Dec 1). Checked against a real 3-stop route from the live API: each leg expands to its steps, minutes are >= 1,
// no images or icons are rendered.
//   Props: leg (LegOut)
//   - A plain <ol> with one <li> per step: the mode label ("Walk", "Subway", "Bus"), with the line as PLAIN TEXT for transit steps
//     (e.g. "Subway A"; no MTA bullet icons or logos, licensing), the instruction text, and the duration as "(N min)",
//     rounded and never below 1 min. The leg header ("N min to next stop") is the <summary> of the <details> in RouteBuilder.jsx.
//   - A leg can be walk-only (one "Walk" step) when walking is the fastest option, e.g. a short hop between nearby places.
//   - Bus steps would only appear once bus GTFS is loaded (stretch); the subway feed is the only transit data today.

const MODE_LABELS = { WALK: "Walk", SUBWAY: "Subway", BUS: "Bus" }

const Steps = ({ leg }) => {
    return <ol>{leg.steps.map((step, i) => <li key={i}>
        <strong>{step.line ? `${MODE_LABELS[step.mode]} ${step.line}` : MODE_LABELS[step.mode]}</strong>: {step.instruction} ({Math.max(1, Math.round(step.duration_seconds / 60))} min)
    </li>)}</ol>
}

export default Steps