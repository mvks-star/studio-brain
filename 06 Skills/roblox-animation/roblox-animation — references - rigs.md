---
type: source
tags: [snapshot, roblox-animation]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/references/rigs.md"
---
> Снимок `rstudio-skills/roblox-animation/references/rigs.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

# Our Blender rigs (studied 27.11, Blender 5.3)

Location (vault, private): `studio-brain/03 References/files/animations/rigs/<Rig>/<Rig>.blend` — one folder = one
.blend with textures packed + this description. Open with script auto-run OFF (default); read embedded scripts first.

## R6IK (`rigs/R6IK/R6IK.blend`) — R6, two-layer rig (author unknown, Spanish bone names)
- **Control armature `Armature`** (visible, animate this one):
  - `MasterControl` (root) → `Torso` → `Head` (Copy Rotation of MasterControl + Damped Track to `seguir` = look target);
  - legs: `LeftUpperLeg` → `LeftLowerLeg` (IK to `LeftLeg-IKTarget`, chain 2) → `Bone.001_L.002` (the leg part);
    same for the right; IK targets parented to `MasterControl`;
  - arms: `RightUpperArm` (Damped Track to `Agarre2` = grip target) → `RightArm.002` (the arm part); left uses `Agarre1`;
  - slider bones (`*_Slider_Bounds/Point`, collection "Sliders") with limit constraints — on-screen sliders.
- **Export armature `__Rig`** (hidden): `HumanoidRootPart` → `Torso` → `Head`, `Left/Right Arm`, `Left/Right Leg` — exactly the
  Roblox R6 part names; each bone follows its control bone with Copy Location + Child Of. **This is the skeleton that
  goes to Roblox** (bake the action onto `__Rig` before FBX export).
- Meshes `Head, Torso, Left/Right Arm, Left/Right Leg` are skinned to `Armature` (one vertex group each); `Sphere*` =
  joint reference markers (collection "Referencias"); `Cube.*`, `Circle*`, `_Shape_*` = custom control shapes.
- **Faces +Y** (front), character left −X, 1 unit = 1 stud. `__Rig` has hide_select on. The texture is a debug
  texture (red FRONT/F, blue BACK/B letters).
- Scene: 60 fps, frames 1-40; actions `Armature`, `ArmatureAction.014` (single poses). Texture packed;
  `R61Tex.png` is referenced but unused and missing (harmless).

## R15_MrXen0 (`rigs/R15_MrXen0/R15_MrXen0.blend`) — "Roblox Blocky R15 RIG" v1.2 by MrXen0
- License: rig free for commercial and non-commercial use, do not sell the rig or modified versions; the UI script is
  personal/educational, no redistribution → keep in the private vault only. Source: mrxen0.gumroad.com.
- One armature `Roblox_R15`, 141 bones, Rigify-like layers (bone collections): DEF, ORG, MCH, BODY, ROOT, HEAD,
  PROPERTIES, ARM_FK/IK.L/R, LEG_FK/IK.L/R.
- **Roblox bones** (export set): `HumanoidRootPart` → `LowerTorso` → `UpperTorso` → `Head`, `Left/RightUpperArm` →
  `LowerArm` → `Hand`, `Left/RightUpperLeg` → `LowerLeg` → `Foot`. Each copies transforms from its ORG/control bone.
- Controls: `ROOT`, `TORSO`, `UpTorso`, `HEAD`; FK chains `FK_UpperArm/LowerArm/Hand.L/R`, `FK_UpperLeg/LowerLeg/Foot.L/R`;
  IK `IK_Hand.L/R`, `IK_LEG.L/R` + poles `POLE_ARM/LEG.L/R`, `IK_SuperArm/SuperLeg`; `FOOT_ROLL.L/R` (heel/toe/side roll).
- `PROPERTIES` bone custom props: `HEAD_FOLLOW`, `ARM_IK_FK.L/R`, `LEG_IK_FK.L/R` (0 FK / 1 IK), `ARM_IK_PARENT.*`,
  `LEG_IK_PARENT.*` (what the IK target follows), `wiggle_enable`.
- Embedded script `MrXen0_R15RIGUI_v1.0.py` (read 27.11, safe: UI panels + IK/FK snap operators only) gives the
  "Rig UI" panels; it only registers if the owner runs it (Text editor → Run) — not needed for scripted animation.
- Meshes are **bone-parented** (not skinned) to the Roblox bones. Scene 24 fps, 1-120 (set 60 fps for Roblox work).
- **Faces +Y** (knee poles at +Y, elbow poles at −Y). All limbs start in IK (`*_IK_FK.* = 1`). `HumanoidRootPart` has no
  constraint (stays put) → moving `ROOT` gives root motion inside the clip; keep `ROOT` still for in-game loops.
- Export note: many MCH/helper bones have the deform flag on → export only the Roblox-named bones (bake, then
  delete/ignore the rest), never "all deform bones" blindly.

## Common rules
- Animate the control layer, bake to the Roblox-named bones, export FBX (owner imports in the Animation Editor /
  Animation importer and publishes; Claude never uploads).
- Before animating: `anim_debug.skin(...)` to compare with references; `unskin()` before saving.
