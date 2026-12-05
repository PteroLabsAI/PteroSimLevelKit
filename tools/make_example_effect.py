"""Runs in the Unreal editor on the kit project and makes the example effects, copies of the engine's templates.

usage: UnrealEditor-Cmd <kit>/PteroSimLevelKit.uproject -ExecutePythonScript=<kit>/tools/make_example_effect.py
       (the project from make_kit.py --out <kit>)
       -ScriptErrorsAreFatal -unattended -nullrhi
The script path must be absolute: the editor runs from its Binaries folder. Without -ScriptErrorsAreFatal a failed run
still exits 0. It keeps an example effect that exists already, so a rerun finishes a run that failed halfway.
"""

import unreal

# The engine's templates draw with the engine's own materials, so the pak needs nothing else of the kit.
# The fountain runs as long as it is shown; the burst and the spray play once and end.
TEMPLATES = "/Niagara/DefaultAssets/Templates/Systems"
EXAMPLES = {
    "/ExampleEffect/Effects/NS_Fountain": f"{TEMPLATES}/FountainLightweight",
    "/ExampleEffect/Effects/NS_Burst": f"{TEMPLATES}/RadialBurst",
    "/ExampleEffect/Effects/NS_Spray": f"{TEMPLATES}/DirectionalBurst",
}


def main() -> None:
    """Copy each template the example's plugin lacks into it and save it."""
    assets = unreal.EditorAssetLibrary
    for system, template in EXAMPLES.items():
        if assets.does_asset_exist(system):
            unreal.log(f"example effect kept at {system}")
            continue
        if not assets.duplicate_asset(template, system):
            raise RuntimeError(f"could not copy {template} to {system}")
        if not assets.save_asset(system, only_if_is_dirty=False):
            raise RuntimeError(f"could not save {system}")
        unreal.log(f"example effect saved at {system}")


main()
