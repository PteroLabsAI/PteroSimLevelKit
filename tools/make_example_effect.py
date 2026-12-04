"""Runs in the Unreal editor on the kit project and makes the example effect, the engine's lightweight fountain.

usage: UnrealEditor-Cmd <kit>/PteroSimLevelKit.uproject -ExecutePythonScript=<kit>/tools/make_example_effect.py
       (the project from make_kit.py --out <kit>)
       -ScriptErrorsAreFatal -unattended -nullrhi
The script path must be absolute: the editor runs from its Binaries folder. Without -ScriptErrorsAreFatal a failed run
still exits 0. It refuses a kit whose example effect exists already.
"""

import unreal

SYSTEM = "/ExampleEffect/Effects/NS_Fountain"
# The engine's template: a spray of sprites on the engine's own material, so the pak needs nothing else of the kit.
TEMPLATE = "/Niagara/DefaultAssets/Templates/Systems/FountainLightweight"


def main() -> None:
    """Copy the template into the example's plugin and save it."""
    assets = unreal.EditorAssetLibrary
    # Refuses an existing target too.
    if not assets.duplicate_asset(TEMPLATE, SYSTEM):
        raise RuntimeError(f"could not copy {TEMPLATE} to {SYSTEM}")
    if not assets.save_asset(SYSTEM, only_if_is_dirty=False):
        raise RuntimeError(f"could not save {SYSTEM}")
    unreal.log(f"example effect saved at {SYSTEM}")


main()
