# Cytronium

A 3D browser sandbox game. You play Cytronium, an original shape-shifting robot who scans vehicles and rebuilds around their parts.

**So far:** a 2 km map with desert, snow, plains and mountains, eight robot bodies, seven vehicles to scan (hatchback, supercar, stealth jet, four-engine transport plane, 6x6 truck, tank, motorcycle), full transformations, a breakable world, and armor that breaks off.

## Play

Host the folder on GitHub Pages (Settings, Pages, deploy from `main`, root folder), then open the site. To run it on your computer, start `python3 -m http.server` in this folder and open `http://localhost:8000`. Opening `index.html` directly does not work, because browsers block model files loaded that way.

| Key | Action |
| --- | --- |
| W A S D | Move and drive. In the jet, W is throttle, A and D turn |
| Mouse (or arrow keys) | Look, aim, climb and dive |
| T | Transform |
| E (hold) | Scan a vehicle |
| Space | Jump, jump again in the air, handbrake |
| Shift | Sprint, boost, afterburner |
| Click (F to put away) | Unfold the weapon and fire. The motorcycle robot slashes with blades. While riding, F swings them out to the sides |
| 1 to 8 | Switch between scanned forms |
| H (hold) | Repair, as a robot |
| K | Take a test hit, to see the damage |
| R (hold), P, M | Rebuild the world and return to the yard, pause, mute |

To land the jet, hold S on the way down: the wheels come out and the nose levels off by itself. Scanned vehicles and settings are saved in your browser.

## Damage

Each form has its own armor bar. At 75, 50 and 25 % a plate breaks off, flies away and leaves the frame under it sparking. Below 25 % the robot limps and walks 30 % slower. Blasts, crashes and very long falls hurt. At zero the robot shuts down for a moment and rebuilds itself. The plates, thresholds and limp speed are at the top of `js/damage.js`.

## Files

- `js/` game code: `game.js` (main loop), `robot.js` (parts and transformation), `anim.js` (walking and aiming), `physics.js` (vehicles), `world.js` (map and biomes), `destruct.js` (breaking the world), `damage.js` (breaking the robots), `stunts.js` (each robot's own transformation move), `reforge.js` (one robot rebuilding into another), `fx.js`, `audio.js`, `env.js`
- `blender/` the models. Open any `.blend` in Blender and scrub the timeline to see vehicle turn into robot (frames 1 to 37 for the scout, supercar, jet mech, titan and motorcycle, 1 to 75 for the others). The game models come from the Python scripts: edit them, then run `pip install bpy` and `python3 build.py truck tank proto world nature`, or `python3 export_game.py scout blade raptor titan recon` for the five new robots
- `assets/` the built models the game loads
- `tools/model.html` model test page
- `lib/` Three.js (MIT licence)

## How a transformation works

Each form is about 80 to 210 rigid parts. Every part has one place on the vehicle and one on the robot, and only slides, folds and rotates between them. Nothing is stretched, morphed or faded. Panels are cut into smaller plates that ripple one after another and sweep around the limbs, while telescoping struts carry them. The scout, supercar, jet mech, titan and motorcycle use a change made in Blender and played back in the game. It takes 1.2 seconds, a little longer for the two aircraft. On top of it every robot has its own moves, standing still and at speed: flips, rolls, spins and leaps, listed at the top of `js/stunts.js`.

Switching from one robot to another folds each old plate flat, turns it inside out and opens it as a plate of the new robot, growing or shrinking on the way.

## Sizes

All forms are true to each other. The motorcycle is 2.2 m long (robot 2.9 m), the cars 4.3 and 4.8 m (5.2 m), the jet 17 m (13 m) and the transport plane 38 m (23 m). The scale numbers are at the top of `js/robot.js`.

## How things break

Buildings, trees and rocks are pre-cut into chunks in Blender. A hit knocks chunks loose. Whatever is left must still be connected to the ground and have enough footing, or it falls as one piece and shatters on landing.

## Later phases

2. Battle axe, enemies, blaster upgrades
3. Raw materials, forging, engine and weapon upgrades, paint
4. Garage, robot upgrade trees, rare and legendary vehicles
