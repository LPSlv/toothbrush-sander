# Toothbrush sander

A 3D-printed sanding head for a Philips Sonicare, designed around the way it moves.
**Simulated only: it has not been printed or tested on a real toothbrush.**

Page, video and build steps: https://lpslv.github.io/toothbrush-sander/

A Sonicare shaft twists about its own axis (about 11° in total, near 260 Hz). A flat pad beside the shaft rocks
onto its edges, so this head is a round barrel centred on the shaft, with a disc on the tip.

    pip install -r requirements.txt
    python cad/build.py --neck 6.5       # STL and STEP; measure your own cut brush neck first
    python sim/simulate.py               # results table, out/results.json
    python sim/checks.py formula         # also: step, assume

`video/` holds the Blender scene and the caption script. Sourced and assumed inputs are listed at the top of
`sim/simulate.py`. The largest unknown is the motor's torque, so results are given for a weak and a strong handle.

Inspired by [@Co_ben_'s OneBlade sander](https://x.com/Co_ben_/status/2135665953463738393).
Unofficial, not affiliated with Philips.
