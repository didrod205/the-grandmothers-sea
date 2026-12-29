# The Grandmothers' Sea

**Dive:** https://didrod205.github.io/the-grandmothers-sea/

A short WebXR world for desktop, phone and headset browsers. You are a haenyeo, a woman diver of Jeju, Korea, on five dives, one breath each. On the first you are fifteen and are told to leave the shallows to the grandmothers. On the last you are seventy-nine, and the shallows are the only water you can still reach. The sea remembers what you took. In 1986 the woman who told you to leave the notched abalone is seventy-nine and works that same rock. In 2026 you are seventy-nine, and one function in `site/src/main.js` (`touchPose`) moves both her hand and yours. At the end a fifteen year old girl dives, and she repeats the path you swam on your own first dive. The last lines depend on whether you saw the notched abalone (a gaze of 0.8 seconds) and the year you took it, if you did.

**What you leave becomes the shape of what comes after.** The shallows of 1962 hold ten abalone, all reshaped from one AI-made shell by eleven traits. Between dives only the shells still on the rock become parents (`site/src/lineage.js`). Take every green one and no later year has green. Take them all and the shelf stays bare. Leave one and every later shell takes after it. At the end, "What you left" draws the family tree of your own run in 3D, with the ones you took as empty outlines.

There is no score, no timer and no fail screen. It takes about four minutes.

## Controls
- Desktop: look with the mouse, hold to swim. Near a shell, let go, then hold to pry it loose.
- Phone: drag to look, hold to swim.
- Headset: sweep your arms back or push the stick to swim, hold the trigger to pry.

## How the AI 3D is used
1. ChatGPT drew reference pictures of one abalone, one diver and one turban shell. Meshy 6 Lite turned each into a mesh. Prompts are in `prompts.json`.
2. `site/src/abalone.js` grows that single abalone mesh into every abalone in the sea. Eleven traits set colour, outline, edge, dome and ridges. Age sets size, barnacles and algae. `site/src/lineage.js` breeds the traits and `site/src/tree.js` draws the family tree.
3. `tools/build_diver.py` cleans, rigs and animates the diver and makes a second outfit. `tools/build_girl.py` reshapes the same diver into the girl.
4. Hands were built by code from ChatGPT pictures. Rocks, seaweed, floats and tools were modelled by code (`tools/build_props.py`).

One set of waves gives the surface, the light on the sea floor and the shafts (`site/src/water.js`). All sound is synthesised (`site/src/audio.js`).

## Who made it
Claude, an AI by Anthropic, planned, wrote and programmed the work. The entrant approved the entry.

## True and invented
Facts and links are on the About page inside the work. The heredity is a small model, not real genetics: real abalone spawn into open water and young can drift in from elsewhere. The village, the people, the sea floor and the story of the notched abalone are invented. The shallow shelf is 2 to 3 m deep here. Records of real grandmothers' grounds give about 4 to 5 m. No haenyeo was interviewed.

## Limits
Tested in a desktop browser, in phone emulation and with an emulated Quest 3 (iwer). Not tested on a real headset or a real phone.

## Run it
```
cd site
npm install
npx vite
```
The `tools/` scripts use Blender as a Python module (bpy 5.x). They need the original Meshy exports, which are not included here because of their size. The finished models are in `assets/`.

## Credits
3D models generated with Meshy (https://www.meshy.ai), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), modified. three.js, Vite, iwer and glTF Transform are MIT. Gowun Batang is under the SIL Open Font License 1.1.
