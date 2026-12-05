# PteroSim Level Kit

Build your own level in Unreal Engine and fly PteroSim over it. This kit cooks the level into a level pak that you copy
into your PteroSim.

## What you need

- **PteroSim 0.6.0 or later**, unpacked. A pak loads in the release it was cooked for: cook it again for a new one.
- **Unreal Engine 5.8**: on Windows from the Epic Games Launcher, on Linux Epic's Linux build.
- **Python 3.10 or later.**
- **Git**, or the kit's ZIP from GitHub.

## 1. Get the kit

```
git clone https://github.com/PteroLabsAI/PteroSimLevelKit
cd PteroSimLevelKit
```

## 2. Try the example

```
python tools/build_pak.py --engine "C:\Program Files\Epic Games\UE_5.8" --pterosim "C:\PteroSim" --level Example --platform Win64
```

`--pterosim` is the folder holding `PteroSim.exe`. On Linux, run `python3`, give `--platform Linux` and the folder
holding `PteroSim.sh`. The cook also writes the kit's Unreal project from your PteroSim and ends with
`Level pak ready: out/Win64/Example`. Copy that folder into `PteroSim/Mods/` of your PteroSim and start it: the Level
menu shows "Example level".

## 3. Make your map

1. Open `PteroSimLevelKit.uproject` in Unreal Engine 5.8.
2. File, New Level, **Empty Level**. Save it anywhere in `Content`.
3. Build it with your own assets or packs from Fab.

- Floors need collision that blocks `WorldStatic`, such as the BlockAll preset.
- No sky, sun, sky light, fog, clouds or unbound post-process volume: PteroSim brings its own.
- No World Partition and no External Actors.
- The map's (0, 0, 0) stands on `--origin` (step 4), with X east, Y south and Z up.

## 4. Make the pak

Save everything, close the editor, and run this in PowerShell or cmd with your own values in place of each `< >`:

```
python tools/make_pak.py --engine "<Unreal Engine 5.8 folder>" --pterosim "<PteroSim folder>" --platform Win64 --map <map> --name <pak name> --planet <planet> --origin <latitude> <longitude> <altitude> --install
```

- `--map`: right-click the map in the Content Browser, Copy Package Path.
- `--name`: letters, digits and underscores, one no other pak uses, such as `Jane_Airfield`.
- `--planet`: `Earth`, `Mars` or `Moon`.
- `--origin`: latitude and longitude in degrees, and altitude in metres above the ellipsoid (WGS84 on Earth), of the
  place the map's (0, 0, 0) stands on.

The script moves the map and what it uses into `Mods/<name>`, cooks the pak and installs it. To change the map later,
open it from `Plugins > <name>` and run the script with `--map /<name>/...`. Restart PteroSim: the map is in the Level
menu, under its planet.

## An effect for a vehicle

From the PteroSim release after 0.6.0 a vehicle shows a Niagara system that an `<effect>` line of its `Visual.xml`
names, such as a rocket's plume. Try the example, a fountain of sprites copied from the engine's template:

```
python tools/build_pak.py --engine "<Unreal Engine 5.8 folder>" --pterosim "<PteroSim folder>" --level ExampleEffect --no-map --platform Win64
```

Copy `out/Win64/ExampleEffect` into `PteroSim/Mods/`, add `<effect asset="/ExampleEffect/Effects/NS_Fountain"/>` to a
vehicle's `Visual.xml` and start PteroSim: the fountain plays at the vehicle's origin while it runs.

For your own effect, make the system anywhere in `Content` of the kit's project, save everything, close the editor, and
run:

```
python tools/make_fx_pak.py --engine "<Unreal Engine 5.8 folder>" --pterosim "<PteroSim folder>" --platform Win64 --asset <system> --name <pak name> --install
```

- `--asset`: right-click the system in the Content Browser, Copy Package Path.
- `--name`: as for a level's pak, and not the name of one.

The script moves the system and what it uses into `Mods/<name>`, cooks the pak, installs it and ends with the line for
the vehicle's `Visual.xml`, such as `<effect asset="/Jane_Effects/Effects/NS_Plume"/>`. Run it again with the same
`--name` to put another system into the same pak. To change a system later, open it from `Plugins > <name>` and run
the same command.

### Placing an effect and driving it from the flight model

An `<effect>` line is placed the way a fixture's line is: `xyz` in metres and `rpy` in degrees, from the airframe or
from the part, gimbal stage or fixture that `parent` names. Each `<param>` inside it sets a float parameter of the
system on every frame of a run, from a JSBSim property:

```xml
<effect asset="/Jane_Effects/Effects/NS_Plume" xyz="-1.2 0 0" rpy="0 0 180" parent="nozzle">
  <param name="Thrust" source="propulsion/engine/thrust-lbs" input="0 50000"/>
</effect>
```

- `name`: a float in the system's User Parameters, written with or without `User.`.
- `source`: the property. It can be one that a logic graph of the vehicle declares and a row of its Controls.xml
  writes from a channel, so a script or the autopilot decides when it changes.
- `input`: the property's values that map to 0 and 1. Past them the parameter stays at 0 or 1.

PteroSim refuses to start a vehicle if its system lacks the parameter, a `<param>` sets one parameter twice, or the
model lacks the property.

The system runs on the simulation's clock. It starts with the vehicle's run, stands still while the run is held,
starts over when the run is reset, and is switched off when the run ends, a crash included.

## When something goes wrong

- The script stops with a message that says what to fix, or where its log is.
- PteroSim places no vehicle on the map: give the floor a collision preset that blocks `WorldStatic`, such as BlockAll,
  and simple collision if its mesh is set to Use Simple Collision As Complex.
- The map is not in the Level menu: search `PteroSim/Saved/Logs/PteroSim.log` for `PteroSimLevels:`.

## For PteroSim's maintainers

A PteroSim release holds, in `LevelKit/`, its registries and the kit project `tools/make_kit.py` wrote, which
`build_pak.py` copies into the kit. `make_kit.py --out <kit folder>` writes that project from a PteroSim tree.
