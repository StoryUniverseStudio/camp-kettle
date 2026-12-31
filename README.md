# Camp kettle

An adjustable sheet metal kettle for Blender, light enough to carry and made to hang over a fire.

![Five kettles made from the same model](images/shapes.jpg)

- **Made like the real thing:** a rolled rim, a lapped side seam, a seam round the bottom, and riveted ears
- **A working handle:** upright for hanging, or folded down to the rim
- **Used:** dents, stains and soot that climbs from the bottom
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Camp kettle.blend`, or append the **Camp kettle** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
3. **For a common size,** use the settings under [Common sizes](#common-sizes).
4. Replace the two placeholder materials. The pictures here show [Tinned iron](https://github.com/StoryUniverseStudio/tinned-iron), with [Forged iron](https://github.com/StoryUniverseStudio/forged-iron) on the handle.

Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Width, Height | The size, without the handle |
| Taper | How much narrower the bottom is |
| Sheet thickness, Rim | The metal, and its rolled edge |
| Handle angle | 0 is upright. About 95 degrees rests on the rim |
| Handle height, Wire | The size of the handle |
| Seed | A different kettle for each number |
| Dents | Knocks, and a rim that isn't quite round |
| Soot | How far up the smoke black reaches |
| Wear | Tin rubbed away on edges and dents |
| Dirt | How dirty it is |
| Metal, Handle metal | The materials |
| Detail | Hero, Standard or Background |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "camp-kettle-180:Hero"
```

| Piece | Size | For |
|---|---|---|
| Camp kettle 180 | 18 × 20 cm | Two people. Handle upright |
| Camp kettle 180 resting | 18 × 20 cm | The same kettle, with its handle down |
| Camp kettle 240 | 24 × 25 cm | A larger group |
| Small kettle 120 | 12 × 13 cm | One person |
| New kettle 180 | 18 × 20 cm | Hardly used, with no soot |

Names, sizes and origins match at every level, so you can swap one level for another.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | Faces on Camp kettle 180 |
||---|---|
| Hero | 318,506 |
| Standard | 4,394 |
| Background | 750 |

![Close-up at Hero detail](images/close-up.jpg)

## Using your own materials

- Four point attributes, from 0 to 1, are there for your materials to use: `soot`, `wear`, `grime` and `cavity`.
- The UV map is called `UVMap`. One unit is 1 metre.

## Hanging it

[Kettle fire](https://github.com/StoryUniverseStudio/kettle-fire) hangs it from a pole between two forked stakes. The size was chosen by eye for two people travelling around 1800. It isn't copied from a particular kettle.

It's empty. Add your own water or stew.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pictures use other repositories, made from the textures below with their colours adjusted.

All textures were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Kettle | Metal 049C | [ambientCG](https://ambientcg.com/a/Metal049C) | Not found | [8K JPG](https://ambientcg.com/get?file=Metal049C_8K-JPG.zip) |
| Handle | Metal 021 | [ambientCG](https://ambientcg.com/a/Metal021) | [CC0 Textures](https://cc0-textures.com/t/cc0t-metal-021) | [8K JPG](https://ambientcg.com/get?file=Metal021_8K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.0.1:** adds tags and a thumbnail to asset.json. The Blender files are the same
- **1.0.0:** first version
