"""Make a pak of an effect, a Niagara system of the kit, for the PteroSim it is given, in one command.

Moves the system and every /Game asset it uses into Mods/<name>, cooks that into out/<Platform>/<name> with
build_pak.py and, with --install, puts it into the PteroSim's Mods folder. It ends with the <effect> line that shows
the system on a vehicle. Run it again with the same --name to put another system into the same pak. Close the kit in
the editor first: the move runs in an editor of its own.
"""

import argparse
import json
import sys

import build_pak
import make_pak
from build_pak import fail


def parse(argv: list[str]) -> argparse.Namespace:
    """The arguments, refusing a name no package root can have and a system in neither Content nor the pak."""
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        parents=[build_pak.release_arguments()],
    )
    parser.add_argument("--asset", required=True, help="the system's package path: right-click it, Copy Package Path")
    parser.add_argument("--name", required=True, help="the pak's name, one no other pak uses, such as Jane_Effects")
    parser.add_argument("--install", action="store_true", help="put the pak into the PteroSim's Mods folder")
    args = parser.parse_args(argv)
    make_pak.check_source("--asset", args.asset, args.name, "/Game/Effects/NS_Plume")
    return args


def check_pak(name: str) -> None:
    """Refuse the pak of a map: an effect's pak lists none, and writing that would take the map out of the menu."""
    descriptor = build_pak.KIT / "Mods" / name / f"{name}.uplugin"
    if descriptor.is_file() and json.loads(descriptor.read_bytes()).get(build_pak.LEVELS_FIELD):
        fail(
            f"Mods/{name} is the pak of a map: give the effect's pak another --name, moving the system into Content "
            f"first if it is in Mods/{name}"
        )


def main() -> None:
    """Move, cook and install."""
    args = parse(sys.argv[1:])
    engine = args.engine.resolve()
    build_pak.check_engine(engine, args.platform, args.name)
    check_pak(args.name)
    build_pak.stage_release(args.pterosim, build_pak.COOKED_PLATFORM[args.platform])
    # Before the move: the editor needs the plugin's root mounted to move the system into it.
    make_pak.write_plugin(args.name, [])
    report = make_pak.run_editor(engine, make_pak.MOVE_EFFECT, args.asset, args.name)
    if report["refused"]:
        fail(str(report["refused"]))
    # stderr writes any character of a path; stdout piped on Windows writes only the ANSI code page's.
    print(f"Moved {len(report['moved'])} packages from Content into Mods/{args.name}.", file=sys.stderr)
    cook = ["--engine", str(engine), "--pterosim", str(args.pterosim), "--platform", args.platform]
    out = build_pak.main([*cook, "--level", args.name, "--no-map"])
    if args.install:
        make_pak.install(out, args.pterosim, args.platform, args.name)
    shown = make_pak.in_plugin(args.asset, args.name)
    print(f'A vehicle shows it with this line in its Visual.xml: <effect asset="{shown}"/>', file=sys.stderr)


if __name__ == "__main__":
    main()
