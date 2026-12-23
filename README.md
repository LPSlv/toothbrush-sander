# Toothbrush sander

A 3D-printed sanding head for a Philips Sonicare, designed around the way it moves.
**Simulated only: it has not been printed or tested on a real toothbrush.**

Page, video and build steps: https://lpslv.github.io/toothbrush-sander/

One printed part pushes onto the metal shaft: no glue, no old brush head. The page builds an STL from your own shaft
measurements, because Philips does not publish the size.

A Sonicare shaft twists about its own axis (about 11° in total, near 260 Hz). A flat pad beside the shaft rocks onto
its edges, so this head is a cone centred on the shaft. Its 10° taper clears the handle, and its inertia is close to the
estimated inertia of an original brush head, to keep the handle near resonance.

    npm install && node cad/build.mjs --d 4 --af 3.4 --len 18   # your shaft: diameter, across the flat, length
    pip install -r requirements.txt
    python sim/simulate.py               # results table, out/results.json
    python sim/optimise.py 155           # shape sweep for one stock-head inertia (g mm2)
    python sim/checks.py formula         # also: step, assume, stall

`video/` holds the Blender scene and the caption script. Sourced and assumed inputs are listed at the top of
`sim/simulate.py`. The largest unknown is the motor's torque, so results are given for a weak and a strong handle.

Inspired by [@Co_ben_'s OneBlade sander](https://x.com/Co_ben_/status/2135665953463738393).
Unofficial, not affiliated with Philips.
