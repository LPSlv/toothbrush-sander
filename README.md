# Sonicare sanding head

A printed cone that turns a Philips Sonicare into a small sander for 3D prints. Simulated, not yet tested on a real toothbrush.

[Download and instructions](https://lpslv.github.io/toothbrush-sander/)

## Why a cone

The shaft twists about its own axis, about 11° in total at 260 Hz. A flat pad beside it rocks onto its edges. A cone centred on it only slides. The 10° taper keeps the handle clear of the work.

| Simulated | Contact time, 1 N push, strong motor | Stalls at, weak to strong motor |
|---|---|---|
| Flat pad | 49% | 0.4 to 3.5 N |
| Cone | 100% | 0.8 to 5 N |
| Tip | 100% | 1.7 to 10 N |

The motor's torque is not published, so the stall range is wide.

## Fit

The shaft size (3.0 mm wide, 2.2 mm thick, last 8 mm cut to 1.7 mm) is measured from [mirabatek's printed copy](https://makerworld.com/en/models/507884-philips-sonicare-handle), not from a metal shaft. The head must not rock: the shaft only swings ±5.5°, and a hole 0.3 mm too thick loses about all of it.

## Build

    npm install && node cad/build.mjs    # options: --d 3 --af 2.2 --len 22
    pip install -r requirements.txt
    python cad/check_fit.py
    python sim/simulate.py
    python sim/checks.py formula         # also: step, assume, stall
    python sim/optimise.py 155

## Sources

- Motion: [Lea 2004](https://pubmed.ncbi.nlm.nih.gov/15575438/), [US7067945](https://patents.google.com/patent/US7067945B2/en), [EP1696818](https://patents.google.com/patent/EP1696818B1/en), [US5189751](https://patents.google.com/patent/US5189751A/en), [US8695143](https://patents.google.com/patent/US8695143B2/en)
- Handle taper: [mwuerms](https://github.com/mwuerms/3ddesigns/blob/master/54_toothbruchholder/tbholder.scad)
- Assumed values: top of `sim/simulate.py`
- Idea: [@Co_ben_'s OneBlade sander](https://x.com/Co_ben_/status/2135665953463738393). Earlier work: [Philips and Oral-B sander](https://makerworld.com/en/models/2313121-philips-oral-b-electric-toothbrush-sander-mod)

Not affiliated with Philips.
