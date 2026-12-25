# Terminus 3D

An idle space-program game for phones. Grow a space center on Terra, buy rockets and payloads, and launch them. Every satellite, station module and outpost becomes a source of resources, and everything keeps producing while you are away. It ends with the Ark leaving the home system.

This is a stand-alone version of Terminus with realistic art rendered from 3D models ("Field station": off-white panels, real hardware, one sun). It shares no code, files, save or settings with any other project.

**Play / install:** https://mgrimstad.github.io/terminus-3d/ (Chrome on Android → ⋮ → Install app)

## How it is put together
Plain JavaScript modules, no build step to run the game.

| Where | What |
|---|---|
| `js/data.js` | the solar system, parts, buildings, research, numbers to tune |
| `js/orbit.js`, `js/vessel.js` | orbits, flight, staging, docking |
| `js/state.js` | saving, the economy, research, missions |
| `js/render.js` | puts each frame together |
| `js/sprites.js` | loads the rendered pictures, lights them for the hour, draws them in metres |
| `js/art2.js`, `js/launchers.js`, `js/depot.js`, `dev/` | which picture goes where: buildings, rockets, station, colonies, Ark |
| `js/ui.js`, `js/main.js`, `js/audio.js` | panels, main loop, sound |
| `sw.js` | offline copy, kept in this game's own database |
| `art/*.webp`, `art/manifest.js` | the pictures (day, and `_n` for the light of lamps and windows) and their sizes in metres |
| `art/src/` | the 3D models, as code |

## Changing the art
Needs Python 3 and Blender's module (`pip install bpy numpy scipy pillow`).

```
RAW=/tmp/raw python3 art/src/build.py b_hangar        # render what matches (add --force to redo; Q=0.4 for a quick draft)
RAW=/tmp/raw python3 art/src/terrain.py land sky worlds   # landscapes, clouds, planets
RAW=/tmp/raw python3 art/src/pack.py                  # trim, convert and list every picture in RAW
```

`pack.py` lists what is in RAW, so keep a full set there. `kit.py` holds the materials, lights and basic shapes; `items.py` one function per object, by level.

## Releasing
Bump `VERSION` in `js/data.js` and in `sw.js`, then push to `main`.

Saves are under `terminus3d.save.v1`. On first launch the game offers to start from a copy of the original Terminus save if one is on the device; it only reads that save.

Fonts: Barlow, Barlow Condensed and IBM Plex Mono (SIL OFL, in `fonts/`).
