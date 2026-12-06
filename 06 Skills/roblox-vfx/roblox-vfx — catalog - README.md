---
type: source
tags: [snapshot, roblox-vfx]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-vfx/catalog/README.md"
---
> Снимок `rstudio-skills/roblox-vfx/catalog/README.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-vfx]] · Репозиторий: [[rstudio-skills]]

# Texture catalogue

1,082 textures. Key → id is in `textures.tsv` and `kit/VFXTextures.luau` (in the Luau module, `-` in keys
becomes `_`: `VX_confetti8x8`). Look at `sheets/sheet-NN.jpg` (60 per sheet, in key order) before you pick.
Names below come from looking at every thumbnail (2026-11-05).

| Prefix | Source folder | Count | What |
|---|---|---|---|
| RG | EffectTemplates/weird rings | 39 | spiky shockwave rings (white, some gold/red) and colour swirl vortexes |
| FX | fire/explosion | 40 | realistic orange flames, fireballs, ember puffs (already coloured: tint lightly) |
| TG | targetting and crosshairs | 40 | white HUD rings, dashed rings, crosshairs, triangles, brackets |
| ST | stars and some other patterns | 38 | stars (solid, outline, in circle), starbursts, fans |
| CP | circular patterns | 32 | sawblade rings, swirl rings, concentric rings, wreaths |
| GB | gunshots/beams | 40 | vertical streaks, muzzle flashes, teardrops, soft light cones |
| CC | more circular patterns w/ cubes | 37 | shutter discs, square frames, pie wipes, donuts |
| SH | shiny stuff | 31 | lens glints / twinkles |
| OR | orbs/spheres/bubbles | 29 | glossy bubbles, glass balls, planets (shaded: not additive) |
| WS | weird symbols | 39 | crowns, damask, hearts, card suits: **white on opaque black** |
| SP | some strange patterns | 35 | spirograph wire rings (some coloured), fans, 3D star |
| XO | additional orbs | 20 | plain shaded spheres → tint for coins, gumballs, balls |
| RS | random stuff | 538 | everything else: smoke, clouds, lightning, fire, magic circles, slashes, cracks, UI icons |
| VX- | VFX folder | 8 | flipbooks (ring 4x4, burst 4x4, pixel circle 8x8, confetti 8x8), flash, glow disc, spark streak |
| WF- | WaterFall | 4 | shimmer strands, lava/foam blob, wave ring, water caustic tile |
| EK | Effects Kit | 117 | kit emitter + beam strip + hologram textures (see VFXPresets) |

Known bad: **RS011, RS176, RS446** are moderated/missing (grey placeholder). EK68's id in the original kit had a
stray `'` and never loaded; VFXPresets.CatGlow uses the fixed id.

## Best picks per job

| Job | Keys |
|---|---|
| Generic soft glow dot | RS140, RS490, RS151, RS309 |
| Flash on impact | RS281 (star flash), RS047*, RS211*, VX-flash, SH026 |
| Flat shockwave ring (ground) | RG001, RG017, RG009 (gold), RS401 (soft), EK117 RingPulse |
| Vortex / portal swirl | RG012 blue, RG039 soft blue, RG006 cyan, RG014 purple, RG023 green, RG008 orange, RS120, RS312 galaxy |
| Sparkle / twinkle | SH016, SH020, SH026, RS481 (crisp 4pt), RS006, RS049, RS154 |
| Stars (rewards) | ST022, ST016, ST015 (solid), ST014 (outline), RS116/RS159 (soft) |
| Coins / balls | XO001-XO020 tinted (LightEmission ≤ 0.2) |
| Paper / confetti bits | RS433, RS268, RS274, RS506 (white blobs, tint any colour) |
| Smoke / dust | RS024, RS103, RS234, RS359, RS008, RS249, RS335 |
| Clouds | RS152, RS308, RS389, RS528, RS450 (cartoon) |
| Fire (coloured) | FX003, FX010, FX027 (big), FX002/FX009 (flame), RS165, RS258, RS536, RS082 fire ring |
| Lightning | RS166, RS416 (big bolts), RS346/RS361 (blue), RS279, RS052, beams LightningBolt / LightningHelix |
| Magic circles (lay flat) | RS209, RS197, RS267, RS273, RS453, RS461*, RS155* |
| God rays / sunburst | RS513, RS515, RS014, RS090* |
| Slashes | RS016, RS203 (cyan), RS505, RS514, RS260*, RS061 |
| Light pillar / beam glow | RS054, GB017, GB033, RS177 |
| Cracks / ground decals | RS089, RS494, RS230, RS418* |
| Hearts / crowns / skull | RS055, RS201, RS523, WS017*, WS005* |
| Speed lines | RS404 (radial anime), RS269, RS493 |

`*` = opaque black background: use **LightEmission = 1** (additive) so the black disappears.

## Every texture, by family (from the sheets)

- RG (shock rings / vortex): white spiky ring = 001,003,005,007,011,016-022,024-032,035,037,038; gold = 002,004,009(yellow spiky); red 010; cyan-edge 015,038; swirl vortex: 006 cyan, 008 orange, 012 blue, 013 magenta, 014 purple, 023 green, 033 lime, 034 teal, 036 orange, 039 blue soft
- FX (fire, all orange realistic): small flame tongue 002,009,011,014,019,026,032,034,035,039; fireball/explosion big 003,004,008,010,012,013,016,017,018,021,024,025,027,028,029,033,036,038; puff/ember cloud 001,006,007,015,020,022,023,030,031,037,040
- TG (white HUD rings, recolourable): segmented dashed rings 001(pentagon blocks),003,008,009,012,013,015,017,023,031,037,038; crosshair+ring 002,004,005,010,014,016,019,022,024,025,027,032,033,035,039; hexagon 011; triangle 020,026,028,030; corner brackets 021; tick ring 006,034; thick ring halves 007,040; polygon outline 036; tri-arm 018; mixed rings 029
- ST (white stars/sparks): solid 5-star 001(outlined),015,016,019,022,023; outline star 014,017,035; patterned star 002,029; star in circle 010,012,026,032,034,036; sparkle/starburst glow 005,021,027,030,031; spinning fan/shutter 003,006,007,008,009,013,037; sunflower/burst ring 004,020,024,033,038; spiky seal 018; hollow pinwheel 025; 4-point star 028; ring of segments 011
- CP (white circular): sawblade/spiky rings 002,007,008,011,014,018,021,023; ring w/ blocks 001,003,005,012; swirl ring 004,010,015; concentric 006,017,022; wavy ring 013; pentagon 020; fine-dot ring 019; gear-ish 009,016
- CP cont: wavy/flower ring 024; swirl 025; leafy wreath ring 026; star-ring outline 027; radial lines burst 028; thin spiky ring 029; thick ring arcs 030; ornate spiky 031; soft glow ring 032
- GB (white streaks, vertical, recolour): thin streak/tracer 001,002,007,008,009,014,019,025,032; muzzle flash/flame up 003,004,005,006,011,012,013,018,020,021,022,023,026,031,037,038; teardrop/drop 010,016,040(drop w tail); light ray/cone (soft spotlight) 017,027,028,029,030,033,034,035,039,015; hollow ellipse 024; capsule bar 036
- CC: shutter disc 001,003; corner gradient 002,006 (square fade); dotted small ring 004; glowing square frame 005,010; segmented ring 007,011; ring 008; soft donut 009
- CC cont: thin rings 012,013,014; shutter/fan discs 015,017,018,019; ring arcs 016; tiny dot ring 021,026; asterisk 022; soft square frame 023,033; radial glow w dot 024,028; lens 025; thick crescent ring 027; pie gradient 030,032 (radial wipe!); fuzzy donut 031,035; square frame 036,037; trapezoid 034
- SH (lens glints/sparkles, white): 4-8 point twinkles 003-006,008,015,016,020-025; glint w/ halo 009,011,013,014,018,026,027; ring 007
- OR (bubbles/orbs, grey-shaded, NOT additive-friendly: use LightEmission 0-0.3): glossy bubble 004,007,008,009,019,023,025,026,029; dark glass 005,010,011,013,016,020,024; planet/rock 006,012,014,017; bubble with core 018,027
- WS (ornaments, WHITE ON OPAQUE BLACK -> need LightEmission=1 so black adds nothing): crowns 005,010,021,029,031; damask 002,004,007,008,011,014,016,018,025,027,034; heart 017,032; spade 030; club 023; cross 024; crescent 015; flame 022; wings 033; swan/swirl 009,012; mandala 006,013; tree-in-circle 019,020; tri 026; tile 001; diamond 003; knot 028
- WS cont: 035-039 damask/lotus (black bg)
- SP (wire/mesh spirograph shapes, some coloured): spirograph rings 002 blue,005,006 yellow,007,008,009 cyan,012 blue,015,019 magenta tri,020,021,022,024 magenta,025,027,028,029 red,030 cyan,032 purple,034 cyan,035; radial lines 001,003,013; 3D star 004; propeller/fan 010,011,014,016,026,031; spiky 017,018,033
- XO (soft shaded spheres, grey): all 001-020 plain sphere shading (use with Color tint, LightEmission 0) -> "solid ball" particles (gumballs, coins-ish, bubbles)
- RS p1: 001 slash claw; 002 noise; 003 drips white; 004 arrowhead; 005 half circle; 006 4pt sparkle; 007 scroll (colour); 008 smoke puff; 009 corner brackets; 010 pentagram(black bg); 011 MISSING placeholder; 012 grid tiles; 013 thin line flare; 014 radial burst; 015 'A' logo; 016 crescent slash arc; 017 rock debris; 018 comet/blob; 019 dot circle; 020 dashed ring; 021 lightning spark; 022 dark smoke; 023 light cone/trapezoid; 024 smoke cloud; 025 tribal (black); 026 arrow up; 027 tiny tip; 028 speed arrow (black); 029 tribal(black); 030 bracket target; 031 < o >; 032 logo; 033 comet; 034 crosshair thick; 035 dot; 036 shape; 037 brush circle stroke; 038 glow ring; 039 frame; 040 no-sign; 041 shine burst(black); 042 ? diamond; 043 soft star; 044 frame; 045 tribal; 046 shatter(black); 047 star flash(black); 048 vertical streaks/rain drips; 049 4pt sparkle; 050 lightning line horizontal; 051 chevrons up; 052 lightning bolt thin; 053 X; 054 light pillar w/ sparkles; 055 heart; 056 eagle; 057 tribal; 058 real fire (colour); 059 sparkle cross; 060 swirl
- RS p2 (061-120): 061 wing slash; 062 dripping goo; 063 arc(black); 064 thin flare line; 065 swirl wisps(black); 066 4pt star glow(black); 067 tri arrows; 068 >< ; 069 scroll+seal; 070 ornate ring(black); 071 glow arc(black); 072 |o|; 073 tri stack; 074 crescent(black); 075 refresh arrow; 076 skull clock(black); 077 star glint; 078 shield; 079 plus; 080 x small; 081 crosshair(black); 082 FIRE RING orange swirl; 083 square frame; 084 sparkle(black); 085 spike/fang; 086 flame tongue soft; 087 crack small; 088 hex logo; 089 ground cracks; 090 radial rays(black); 091 circles; 092 tribal flame(black); 093 brush ring(black); 094 dust motes; 095 tribal(black); 096 soft 4pt glow; 097 grunge frame; 098 grunge streaks; 099 tri; 100 ring w bar; 101 blocks; 102 shockwave dust ring; 103 smoke puff; 104 radial dashes burst; 105 aurora streaks(black); 106 soft dark; 107 dirt/mud splat; 108 arrow; 109 crack faint; 110 crosshair; 111 crosshair; 112 crescent ring; 113 tri; 114 3-part ring(black); 115 play arrow; 116 soft star; 117 bracket; 118 4 arrows; 119 arc glow top; 120 swirl vortex
- RS p3 (121-180): 121 soft star; 122 frame ring; 123 scope; 124 radiation; 125 square ring; 126 cross block; 127 tri ring; 128/129 tribal(black); 130 smoke ring; 131 sword; 132 spade; 133 glow ring(black); 134 glow arc ring; 135 segmented ring; 136 icicles/drips white; 137 chevron stack; 138 soft square; 139 edge tear; 140 SOFT GLOW DOT (best generic glow); 141 lightning small(black); 142 tri logo; 143 soft star; 144 spark burst small; 145 bubble(black); 146 hex glint; 147 seg ring; 148 double ring; 149 no sign; 150 ring(black); 151 tiny soft glow; 152 CLOUD (colour white puff); 153 crystal; 154 4pt sparkle; 155 rune ring(black); 156 block cross; 157 flare line; 158 hex shard; 159 soft star; 160 >>> chevrons; 161 target; 162 roll; 163 hexagram(black); 164 rune(black); 165 REAL FIRE (colour); 166 LIGHTNING BOLT (vertical, grey bg); 167 explosion spikes (colour orange); 168 tri; 169 tiny dot; 170 4pt sparkle; 171 ghost flame white; 172 blue lightning thin; 173 checker; 174 tribal(black); 175 frame; 176 MISSING; 177 vertical light streaks; 178 water splash/foam; 179 lightning(black); 180 play
- RS p4 (181-240): 183 shard burst(black); 184 flame wisp; 185 arc smile; 188 target rings(black); 191 spark dust; 192 spiral hex; 193 flare line; 194 target arrows; 195 lightning line h; 197 MAGIC CIRCLE hexagram(black); 198 dark streaks(black); 199/200 tribal wings(black); 201 crown; 202 radial burst(black); 203 cyan SLASH arc (colour); 204 spark dust; 205 4pt star; 206 diamond grid; 207 radial lines circle(black); 208 pie ring; 209 MAGIC CIRCLE ornate(black); 210 >>> ; 211 IMPACT star burst(black); 212 sparks orange (colour); 213 F logo; 214 target; 215 dust ring(black); 216 comet blob; 218 4 arrows target; 219 LEAVES green (colour); 220 smoke wisp; 221 rubble/stones tile; 222 grid; 223 quarter arc; 224 diamond; 225 spiral(black); 226 flare streak; 227 rune(black); 228 thin ring; 229 comet; 230 crack web; 231 target; 232 4pt star; 233 tri; 234 SOFT CLOUD puff; 235 wisps(black); 236 tornado/smoke column; 237 sparkle; 238 burst blob; 239 frame; 240 arrow loop
- RS p5 (241-300): 241 cube; 242 swirl dark(black); 244 shield; 246 burst flower(black); 247 sparkle in rounded square; 248 vertical gradient; 249 smoke puff; 250 lightning cyan thin; 252 noise web; 253 soft flame drop; 254 orb ring sparkles(black); 255 7pt star; 256 rune(black); 257 lightning squiggle(black); 258 REAL FIRE big (colour); 259 line; 260 claw slashes(black); 261 zigzag; 262 thick ring; 263 smile arc glow; 264 4pt target; 265 noise; 266 crosshair ticks; 267 MAGIC CIRCLE(black); 268 blob; 269 speed lines diagonal (comet rain); 270 starfield(black); 271 rune(black); 272 radial gradient disc; 273 MAGIC CIRCLE pentagram; 274 blob; 275 chevron; 276 tri(black); 277 smoke faint; 278 stripes; 279 lightning branch; 280 parchment; 281 STAR FLASH; 282 soft dome glow; 283 |o|; 284/285 arrows; 286 constellation; 287 tiny glint; 288 stone wall tile; 289 x crosses (twinkle); 290 noise dark; 291 bracket; 292 flare; 293 wisp; 294 glow disc(black); 295 tribal(black); 296 small burst; 297 crescent(black); 298 glint; 299 tribal(black); 300 ring target
- RS p6 (301-360): 301 wavy smear; 302 FIRE swirl (colour); 303 debris dark; 304 ROCKS (colour); 305 eye; 306 arc glow; 307 dark vignette; 308 CLOUD white; 309 soft dot; 310 square frame; 312 GALAXY swirl; 313 heart wings(black); 315 flame drop; 316 bracket ring; 318 streak; 321 clouds noise tile; 322 lightning line; 323 spike burst; 324 ring pie; 325 parentheses; 326 flame lick; 327 soft star; 328 vertical streaks; 329 disc swirl; 330 streak; 331 tribal(black); 332 smoke; 334 4pt thin star; 335 smoke puff; 336 smoke ring; 337 line(black); 339 flame drop; 340 dot(black); 341 tribal turtle(black); 342 light gradient corner; 344 crack faint; 345 vertical streaks; 346 BLUE LIGHTNING (colour); 347 ring half; 348 dot(black); 349 ring broken; 350 swirl(black); 352 burst blob; 353 chevrons; 354 lines; 355 smoke; 357 ring; 358 frame corners; 359 DUST CLOUD; 360 ball quarter
- RS p7 (361-420): 361 blue lightning; 362 zigzag smear; 363 radial dashes; 364 crescent; 365 cobble tile; 366 debris; 367 triforce; 368 radial wave rings; 369 electric ring(black); 370 eye ornament(black); 373 flare; 375 ring broken; 376 seg ring; 377 smoke faint; 378 disc slice; 379 5pt thin star; 380 FLAME column white (ghost fire); 381 plus ring; 383 dark dust; 384 crosshair(black); 385 wood grain; 386 4pt diamond star; 387 smoke; 388 brackets; 389 CLOUD; 390 parchment; 391 tribal flame(black); 392 ! ; 393 blue lightning; 394 bubble eye; 396 tribal(black); 397 drips; 398 ring+disc; 399 ( . ); 400 dark ring vignette(black); 401 GLOW RING soft; 402 tri(black); 403 broken heart; 404 speed lines radial (anime); 405/406 tribal(black); 407 hex; 409 SOLID DISC; 410 smoke faint; 411 target; 412 club; 413 ellipse ring(black); 414 noise; 415 smoke; 416 LIGHTNING bolt white; 417 sparkle orb(black); 418 cracks(black); 419 tribal(black); 420 chevron
- RS p8 (421-480): 421 smoke dust; 423 lightning faint; 424 arc glow; 425 tribal(black); 426 light fan rays(black); 427 soft ring; 428 heart small; 429 soft square glow; 430 gem; 431 rounded frame; 433 blob; 435 soft ring; 436 bracket ring; 437 halftone disc; 438 soft star; 439 tribal; 440 smoke; 444 GLOW RING sparkles(black); 445 streak; 446 MISSING; 447 streak; 448 spark burst; 450 cartoon smoke clouds (swirls); 453 MAGIC CIRCLE(black); 454 streak; 457 streak; 458 tear edge; 460 smoke dark; 461 MAGIC CIRCLE star(black); 463 GOLD sun ring (colour, black bg); 464 half disc; 465 FIRE (colour); 466 arrows in; 467 dust; 469 crescent; 470 crescent glow(black); 471 comet; 473 ring+disc; 477 brick tile; 479 line(black); 480 glint
- RS p9 (481-538): 481 4pt STAR crisp; 482 faint ring; 483 lens glint; 486 arc faint; 487 debris; 488 black; 489 soft ring; 490 SOFT GLOW; 491 swirl bubble; 492 impact crack small; 493 slash lines diagonal; 494 cracks; 495 crosshair; 496 dot oval; 497 burst(black); 498 checker frame; 499 target(black); 500 ring arcs; 501 water vortex ring; 502 small ring; 503 rocks brown (colour); 504 square(black); 505 arc slash; 506 blob; 507 smoke; 508 streak; 509 burst dark(black); 510 crescent thin; 511 chevrons; 512 ring w 4 bars; 513 RADIAL RAYS sunburst (great for god-rays BG); 514 green slash arcs; 515 radial rays soft; 516 impact glass(black); 517 target(black); 518 spark explosion(black); 519 tri; 520 swirl(black); 521 lightning(black); 522 lightning faint; 523 SKULL; 524 dashes; 525/529/530/531/534/535/537 tribal(black); 526 arc; 527 star rays dark(black); 528 CLOUD; 532 ring arrows; 533 lightning; 536 FIRE (colour); 538 arrows in
