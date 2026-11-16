// frontend/src/components/Steps.jsx: the turn-by-turn list for one leg.
//
// TO BUILD
//   Props: leg (LegOut)
//   - Show the leg header: "From <place> to <place> · N min".
//   - For each step: mode label (Walk / Subway / Bus), instruction text, duration in minutes
//     (round up to at least 1), and `line` as PLAIN TEXT only (e.g. "Line 4"). Do NOT render MTA
//     bullet icons or logos (licensing).
//   - Plain list/<ol>; no fancy styling required.
