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
2. **For the Hero file,** see [Getting the Hero file](#getting-the-hero-file). It's too big to keep in git.
3. **For a ready-made one,** append it from the Hero, Standard or Background file.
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


## Ready-made pieces

| Piece | Size | For |
|---|---|---|
| Camp kettle 180 | 18 × 20 cm | Two people. Handle upright |
| Camp kettle 180 resting | 18 × 20 cm | The same kettle, with its handle down |
| Camp kettle 240 | 24 × 25 cm | A larger group |
| Small kettle 120 | 12 × 13 cm | One person |
| New kettle 180 | 18 × 20 cm | Hardly used, with no soot |

Names, sizes and origins match in every file, so you can swap one level for another.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | File | Faces on Camp kettle 180 |
|---|---|---|
| Hero | `Camp kettle - Hero.blend` | 318,506 |
| Standard | `Camp kettle - Standard.blend` | 4,394 |
| Background | `Camp kettle - Background.blend` | 750 |

![Close-up at Hero detail](images/close-up.jpg)

## Using your own materials

- Four point attributes, from 0 to 1, are there for your materials to use: `soot`, `wear`, `grime` and `cavity`.
- The UV map is called `UVMap`. One unit is 1 metre.

## Hanging it

[Kettle fire](https://github.com/StoryUniverseStudio/kettle-fire) hangs it from a pole between two forked stakes. The size was chosen by eye for two people travelling around 1800. It isn't copied from a particular kettle.

It's empty. Add your own water or stew.

## Getting the Hero file

`Camp kettle - Hero.blend` is 59 MB, so it's attached to the [release](https://github.com/StoryUniverseStudio/camp-kettle/releases) and doesn't come with a clone. Either:

- **Use the tool:** put [Asset format](https://github.com/StoryUniverseStudio/asset-format) beside this folder and run `python3 asset-format/asset_tool.py fetch camp-kettle`. It downloads the file and checks it.
- **Or by hand:** download `Camp.kettle.-.Hero.blend` from the release, rename it to `Camp kettle - Hero.blend`, and put it in this folder.

## Rebuilding it

The scripts that make these files are in `source`. From this folder, run:

```
blender -b --factory-startup --python-exit-code 1 -P source/build.py
```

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

- **1.0.1:** adds tags and a thumbnail to asset.json. The Blender files are the same
- **1.0.0:** first version
