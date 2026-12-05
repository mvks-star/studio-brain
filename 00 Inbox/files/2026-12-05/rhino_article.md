# How to Make Anything in 3D With Claude and Blender (Full Course)



Source: https://x.com/i/article/2126295712283435008 (Rhino, @0xRhinoX, 2026-11-27)



The full 3D course for 2027: setup, 7 kinds of 3D work and every prompt. Save it.

Everyone who has opened Blender knows how it goes. Hundreds of hotkeys, a donut tutorial, and a whole weekend gone before anything on screen looks like the thing in your head.

You can skip most of that now. Claude already knows Blender: its Python API, every modifier, both render engines. You describe the object, Claude writes the code, Blender builds it, and then Claude looks at the render and fixes what's off.

Here's what that looks like. Arafune let Opus 5.5 use Tripo for models, and it used it for about 5% of the scene. It modelled the rest itself and wrote most of the shaders:

[embedded post: https://x.com/i/status/2118582485412131107]

You still need an eye for what looks wrong. You don't need the hotkeys.

This guide gets you from an empty scene to a finished render, a short animation or a file for your game, website or 3D printer, with a prompt for every step.

---

## The short version

```
YOU      describe the object
 │
 ▼
CLAUDE   writes Python
 │
 ▼
BLENDER  builds it, renders
 │
 ▼
CLAUDE   compares with the reference
 │       wrong? fixes, max 3 rounds
 ▼
YOU      OK → next part
```

- Set up once: Blender MCP if you want to watch Claude work in the Blender window, Claude Code with Blender in the background for big builds.

- Use code for anything you could measure with a ruler. Use a 3D generator for anything you'd have to sculpt.

- Give Claude numbers before geometry, one part per prompt, and a render to compare after every change.

- Light, render, animate and export are prompts too.

---

## Start here: set it up once

There are two ways to connect Claude to Blender. Most people end up using both.

```
ROUTE 1 · BLENDER MCP
Claude ──▶ Blender window
   ▲             │
   └─ screenshot ┘
you watch every step
best for learning and fixes

ROUTE 2 · CLAUDE CODE, NO WINDOW
Claude Code ──▶ build.py
     ▲             │
     │        blender -b
     │             │
     └─ render.png ┘
runs for hours on its own
best for big builds and renders
```

Route 1: Blender MCP. Claude drives the Blender window you have open. You see every object appear, and Claude takes viewport screenshots to check its own work.

1. Install Blender (free) and Claude Code or Claude Desktop.

1. Install the Blender MCP add-on from github.com/ahujasid/blender-mcp: in Blender, Edit > Preferences > Add-ons > Install from Disk, pick addon.py.

1. Add the server to Claude Code with the command below.

1. In Blender press N, open the BlenderMCP tab in the side panel and click Connect.

1. Ask Claude: "List the objects in the open scene." If it answers with the default cube, camera and light, you're connected.

```
claude mcp add blender uvx blender-mcp
```

The add-on runs any Python Claude sends, so save your file before each session.

Route 2: Claude Code with Blender in the background. Claude writes a Python script, runs Blender with no window, renders, and opens the image to check it. Nothing depends on a window staying open, so this is the route for long jobs.

Put this in the CLAUDE.md of your project folder once:

```
# Blender
- Blender path: /Applications/Blender.app/Contents/MacOS/Blender (Mac). Change it for Windows or Linux.
- Run scripts as: blender -b scene.blend --python script.py
- Keep every step as its own .py file so it can be rerun after any change.
- Units: metres, real size. Origin at the base centre. Z is up.
- After every change: render a 768 px preview, open it, list what is wrong.
- Max 3 fix rounds per part, then stop and show me.
```

Which Claude to use:

```
MODEL       USE IT FOR
──────────  ─────────────────────────
Opus 5.5    almost everything
Fable 5.2   long jobs, whole scenes,
            leading Opus agents
Sonnet 5.5  simple parts, variants
```

There are free tools that make Claude better at every step below, from retopology to UVs and LODs. This list is a good place to start:

[embedded post: https://x.com/i/status/2123879132090245223]

---

## The one rule: code, generator or you

Before you prompt anything, decide where the shape comes from.

```
Could you measure it with a ruler?
  YES → CLAUDE + CODE
        consoles, phones, furniture,
        cars, buildings, weapons
  NO
  ▼
Would you have to sculpt it?
  YES → 3D GENERATOR
        faces, animals, monsters,
        cloth folds. Then Claude
        cleans, rigs and animates it
  NO
  ▼
Is it about the look or feel?
  → YOU
    which version, the light,
    when it's done
```

Claude is weak at copying a sculpted shape from a picture: a character built from code comes out looking like a toy robot. Most good scenes mix all three, for example a generated character in a coded room with your call on the shot.

---

## 1. Give Claude a reference it can measure

This is where most first attempts fail. An AI image of a product shows it in perspective, with shadows, and its views don't agree with each other. Claude can look at that picture but can't measure it, so it guesses, and parts float in the air.

Get flat views first. Ask any image tool, or use real photos taken straight on:

```
Orthographic front view of [object], exactly front-on, no perspective.
Plain white background, flat light, no shadows, no reflections.
Same scale as the side and top views. Nothing cut off at the edges.
```

Then make Claude write the numbers before it builds anything:

```
Read front.png, side.png and top.png. Before modelling anything, write parts.json:
every part of the [object] with its size in cm, its position from the base centre,
its colour and material, and which part it attaches to.
Show me the list and wait for my OK.
```

Check the list yourself. A wrong number here costs you one line to fix. After modelling, it costs a rebuild.

If you know any real size, give it to Claude: a bank card is 85.6 × 54 mm, a door is about 2 m tall. Everything else scales from it.

---

## 2. Hard-surface objects, part by part

```
reference
    ▼
parts.json ── you check the numbers
    ▼
build one part ◀───────┐
    ▼                  │
render, compare        │
    ├── wrong: fix ────┤ max 3
    ▼ right            │
next part ─────────────┘
    ▼ all parts done
assembly check by numbers
```

Build one part per prompt, in a fresh session each time. A whole-object prompt re-renders everything on every fix, and the screenshots fill Claude's context until it starts forgetting the first parts.

```
Build part "[name]" from parts.json in a Blender script.
Use primitives and modifiers: bevel the hard edges, mirror what is symmetric,
array what repeats. No downloaded models.
Render it next to the reference from the same angle and list the differences in cm.
Fix and rerender, max 3 rounds.
```

When all parts exist, check the assembly with numbers as well as your eyes:

```
Load all parts. For every part print the gap to the part it attaches to
(must be 0, nothing floating), any overlaps, the total triangle count
and the overall size against parts.json.
Render front, side and 3/4 views and open them.
```

For an exploded view, the shot that makes people stop scrolling:

```
Make an exploded view: move every part outward along the axis it was assembled on,
in assembly order, with even gaps. Keep the camera fixed. Render it.
```

Bigger objects work the same way with more hands. Here Fable 5.2 led three Opus 5.5 agents and built a glass keyboard from scratch in about 7 hours:

[embedded post: https://x.com/i/status/2121671659371585638]

The same idea scales up to a 100-foot walking robot, built in code from one reference image:

[embedded post: https://x.com/i/status/2122464141990588795]

---

## 3. Buildings and whole streets

Don't model ten houses. Ask for a generator that makes as many as you want:

```
Write buildings.py: one function per building type (house, shop, tower) with
width, depth, floors, roof type and colour as parameters. Windows and doors placed
by rule, flat colours. Build 10 variants from different seeds, line them up,
render the row and open it.
```

Then a street:

```
Write street.py: a 200 m street with pavements, kerbs, lamp posts every 25 m,
parked cars and trees. Place buildings from buildings.py along both sides
with random seeds, no two neighbours the same. Add a sun and render from eye height.
```

```
buildings.py  one function per type
    ▼
10 variants   different seeds
    ▼
street.py     200 m, props, 2 sides
    ▼
district.py   streets on a grid
```

Keep buildings and street props in code. Image-to-3D generators return almost square shapes, so a bus or a fence stretched to real length comes out flat and blurry.

This is how far the generator approach goes, a whole Miami-style town with 2,538 assets:

[embedded post: https://x.com/i/status/2123905539063336984]

---

## 4. Characters and creatures

Here the generator makes the shape and Claude does everything after it.

```
1  turnaround sheet  A-pose, empty hands
2  3D generator      Tripo, Hunyuan3D
3  import, clean     scale, normals
4  joints            on a 5 cm grid
5  armature, weights
6  pose test         find the stretch
7  animations
8  export
```

Draw a sheet the generator can read:

```
Character turnaround sheet: front, side, back. Orthographic, same height,
A-pose with arms away from the body, legs apart, empty hands.
Light grey background, flat even light, no shadows.
```

Generate the model in Tripo, Hunyuan3D or another tool, then bring it into Blender:

```
Import model.glb. Face it forward, feet on the floor, height [1.8] m, apply transforms.
Merge duplicate vertices, recalculate normals, list holes and loose parts.
Make a copy reduced to [20,000] triangles that keeps the textures.
Render front and back and open them.
```

Then the skeleton and a first test:

```
Find the joints on front and side renders with a 5 cm grid: hips, spine, neck, head,
shoulders, elbows, wrists, knees, ankles. Build an armature on them with standard
bone names and bind the mesh. Pose test: arms up, a step, head turned.
Render each pose and show me where the mesh stretches.
```

Clothes that stretch when an arm moves are the most common problem with generated characters. The fix is weight rules by body part, and @0xKense1 covers it step by step:

[embedded post: https://x.com/i/status/2118717647357395170]

---

## 5. Materials, light and the product shot

A good model in bad light looks cheap. This step makes a render look like a photo.

```
Give every part a procedural material: matte plastic, brushed metal, glossy black,
rubber, glass. No image textures. Small roughness variation so nothing looks
perfectly clean.
```

```
         RIM (behind)
              │
              ▼
KEY ──▶   OBJECT   ◀── FILL
big, soft,    ▲        half the
45° left      │        key, right
         CAMERA 85 mm
```

```
Set up a studio product shot: dark grey seamless background, one large soft key light
at 45 degrees, a fill light at half strength on the other side, a rim light behind.
Camera at 85 mm, slight depth of field on the hero part.
Render in Cycles on the GPU with denoising, 1920x1080. Open it.
```

If the render looks flat, ask for one change at a time ("key light bigger and closer", "rim light warmer") instead of a new setup.

The same works for a scene you love from a film or a game. Give Claude the frame and rebuild it:

[embedded post: https://x.com/i/status/2114321001672831048]

For a turntable, the simplest video that always works:

```
Turntable: rotate the object 360 degrees over 240 frames at 30 fps, smooth start
and stop, camera fixed. Render an Eevee preview first. If I approve it, render
the final in Cycles.
```

```
ENGINE  SPEED        USE IT FOR
──────  ───────────  ─────────────
Eevee   sec / frame  previews
Cycles  min / frame  final renders
```

---

## 6. Animation and short films

Claude animates in code, so you describe motion the way you'd describe it to a person: what moves, when, and how fast.

An assembly animation works best for objects:

```
Animate the assembly: start from the exploded view, bring parts in one at a time in
reverse assembly order, 12 frames per part, ease out, a small overshoot on the
last frame. Slow camera push-in over the whole clip. Eevee preview first.
```

A short film starts as a shot list:

```
Write a shot list for a [30]-second film about [story]: for each shot the camera
position and lens, what moves, and the length in frames. Wait for my OK.
Then build one shot per script, render each as an Eevee preview and show me.
```

```
shot list ──▶ your OK
    ▼
one script per shot
    ▼
Eevee previews ── not right? change
    ▼ OK
Cycles final
```

Approve the previews before any final render. A Cycles film can take hours, and a fix after the final means rendering it again.

Expect revisions. This piece took 9 rounds of feedback in Claude Code with Blender:

[embedded post: https://x.com/i/status/2121982602122760352]

And this is the ceiling right now: a 2-minute 4K film from one prompt on Fable 5.2, every asset built in Python, about 4.5 hours:

[embedded post: https://x.com/i/status/2121642720045261185]

---

## 7. Export: games, websites, 3D printing

```
TARGET     FORMAT  CHECK AFTER IMPORT
─────────  ──────  ──────────────────
website    GLB     size, 1024 px tex
Unity, UE  FBX     scale 1, bones
Roblox     FBX     <20k tris per mesh
3D print   STL     closed, walls 2 mm+
```

For a website (three.js and similar):

```
Export a GLB with modifiers applied, one node per part, names kept.
Then make a web copy: reduce to [100,000] triangles, textures at 1024 px,
compress it. Print both file sizes.
```

For Unity or Unreal:

```
Export an FBX: mesh, armature and all animations, scale 1, Add Leaf Bones off.
Import it back into an empty scene, play every animation and print the bone count,
triangle count and height.
```

A full room built in Blender and moved into Unreal Engine 5 with Opus 5.5, without opening a 3D app by hand:

[embedded post: https://x.com/i/status/2111849852350894319]

And a game you can actually play, built with Opus 5.5, Blender and Unreal:

[embedded post: https://x.com/i/status/2115106296794104086]

For Roblox, keep each mesh under 20,000 triangles and check the size after import, because the importer can rescale the whole file.

For a 3D printer:

```
Prepare [object] for 3D printing: one closed mesh, no holes, no inside faces,
walls at least 2 mm thick, flat base. Run the 3D-Print Toolbox checks and fix
what fails. Export STL in millimetres.
```

---

## When it breaks

```
parts float or overlap
  → flat views + parts.json (1)
"done", but nothing in the scene
  → list objects after each change
forgets earlier parts
  → 1 part per session, 768 px
black faces, odd shading
  → recalculate normals
pink objects in the render
  → pack textures into the .blend
black render
  → test light, camera not inside
boolean leaves holes
  → Exact solver, cut, then bevel
wrong size after export
  → apply transforms first
clothes stretch on the rig
  → weights by body part (4)
Blender MCP stops answering
  → click Connect again (N panel)
```

Only one Claude session can be connected to Blender MCP at a time, so close the other one if Connect keeps failing.

---

## Summary

You don't have to learn Blender's buttons to make 3D anymore. Set Claude up once, through Blender MCP or Claude Code, and decide where each shape comes from: code for anything you can measure, a generator for anything you'd sculpt. Give Claude flat references and real numbers, build one part at a time and check every render. The same loop covers streets, characters, product shots, animation and export to a game, a website or a printer.

```
SETUP   MCP to watch, Claude Code
        for big jobs
DECIDE  ruler → code
        sculpt → generator
        taste → you
REF     flat views + parts.json
BUILD   1 part, render, fix x3
SCALE   generators for streets
CHAR    generate, clean, rig, test
LOOK    3 lights, 85 mm, Cycles
MOVE    shot list, Eevee, Cycles
SHIP    GLB web, FBX engine,
        STL print, check again
```

What's left for you is knowing what you want and saying it clearly.

I test every new model on jobs like this. Follow me so you know which one to use before you spend a weekend on it.