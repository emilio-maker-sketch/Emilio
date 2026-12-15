# Looks: six tested starting points

Each look below is a complete set of values for the starter (`templates/starter/index.html`): stage, fog, lights,
materials, accents and title CSS. Pick the one the brief points to, then adapt it to the brief: brand colours go on
the hero or the title, and the camera and pacing follow the content. A look is a starting point, not a template to
repeat; two briefs that ask for different things should not end up with the same look.

Every look was rendered from the starter at 960x540 and passed `--qa` with no warnings.

| The brief says | Look |
|---|---|
| tech launch, gaming, esports, music, nightlife, "futuristic", "neon" | [Neon night](#neon-night) |
| premium product, watch, phone, cosmetics, car, "elegant", "Apple-style" | [Dark studio](#dark-studio) |
| app, SaaS, fintech, health, education, corporate explainer, "clean", "light", "friendly" | [Bright minimal](#bright-minimal) |
| luxury, brand story, real estate, food and drink, "warm", "cinematic", "emotional" | [Golden hour](#golden-hour) |
| science, AI, space, announcements, meditation, ambient loops, "dreamy", "cosmic" | [Deep space](#deep-space) |
| social clips, sales, youth brands, kinetic type, "bold", "fun", "colourful" | [Bold pop](#bold-pop) |

When the brief names its own colours or mood, those win; use the closest look only for the values it does not give.

## How to apply a look to the starter

Replace these parts of the starter's `index.html`; everything else (timeline, camera path, particles code) stays:

1. the `createStage({...})` call and the `scene.fog` line,
2. the hero `material`, the floor `material` and the ring colours (`glow(hex, k)`),
3. the key light and the two rim lights (colour, intensity),
4. the particle `color`, `opacity` and `blending`, or remove the particles,
5. the `#title` CSS,
6. the exposure in `update(t)`: `toneMappingExposure = EXPOSURE * (0.2 + 0.8 * seg(t, 0, 0.8, ease.outCubic))`.

Bright looks use a shadow-only floor (`ShadowMaterial`) so the floor melts into the background with no horizon line:

```js
const floor = new THREE.Mesh(new THREE.CircleGeometry(40, 96), new THREE.ShadowMaterial({ color: 0x1b2a4a, opacity: 0.18 }));
```

## Neon night
Near-black blue base, cyan and magenta glow, strong bloom, fog. This is the starter's own look.
```js
createStage({ background: 0x04050a, envIntensity: 0.3, bloom: { strength: 0.6, radius: 0.4, threshold: 1.1 } });
scene.fog = new THREE.FogExp2(0x04050a, 0.045);                                   // exposure 1.0, fov 40
hero:  MeshPhysicalMaterial({ color: 0x8090d0, metalness: 1, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.3 })
floor: MeshStandardMaterial({ color: 0x05060c, metalness: 0.5, roughness: 0.55 })
rings: glow(0x2de2ff, 3), glow(0xff2d95, 7)                                       // pink needs more to look as bright
key:   DirectionalLight(0xffffff, 1.6); rims: PointLight(0xff2d95, 60), PointLight(0x2de2ff, 60)
dust:  0xbfe9ff, opacity 0.8, AdditiveBlending
```
```css
#title { color: #fff; font: 700 6.2vh/1 "Segoe UI", Arial, sans-serif; letter-spacing: .04em;
         text-shadow: 0 .3vh 1.6vh rgba(0,0,0,.7), 0 0 2.4vh rgba(80,220,255,.45); }
```
Camera: orbit plus push-in, 8-12 s. Watch out: more than two accent colours turns it into a rainbow.

## Dark studio
Charcoal studio, soft key light, warm and cool rims, glossy floor reflection, almost no bloom. Quiet and expensive.
```js
createStage({ background: 0x0b0c0f, envIntensity: 0.8, bloom: { strength: 0.25, radius: 0.4, threshold: 1.4 } });
scene.fog = new THREE.FogExp2(0x0b0c0f, 0.03);                                    // exposure 0.9, fov 30
hero:  MeshPhysicalMaterial({ color: 0x15161a, metalness: 0, roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.1 })
floor: MeshStandardMaterial({ color: 0x0a0b0e, metalness: 0.8, roughness: 0.25 })
rings: one thin line, glow(0xd8dde6, 1.6), or none
key:   DirectionalLight(0xffffff, 2.2); rims: PointLight(0xffe6c8, 40), PointLight(0xc8dcff, 40)
dust:  none
```
```css
#title { color: #e8e8e8; font: 300 5vh/1 "Segoe UI", "Helvetica Neue", Arial, sans-serif; letter-spacing: .3em; }
```
Camera: slow turntable or a 30-60 degree orbit, long lens (fov 30), 10-15 s. Watch out: the environment does the
work here; if the product looks flat, raise `envIntensity` before adding lights.

## Bright minimal
Light grey seamless background, matte brand-coloured hero, soft shadow, no bloom. Friendly and clear.
```js
createStage({ background: 0xeef0f3, envIntensity: 0.6, bloom: null });
scene.fog = new THREE.FogExp2(0xeef0f3, 0.02);                                    // exposure 0.85, fov 35
scene.add(new THREE.HemisphereLight(0xffffff, 0xdfe3ea, 1.2));                    // soft fill instead of rim lights
hero:  MeshStandardMaterial({ color: 0x3b6cff, metalness: 0, roughness: 0.45 })   // the brand colour
floor: ShadowMaterial({ color: 0x1b2a4a, opacity: 0.18 })
rings: plain colours, no glow: 0x3b6cff, 0xff8a3d
key:   DirectionalLight(0xffffff, 1.4); rims: none
dust:  0x8aa0c0, opacity 0.4, NormalBlending (additive dust disappears on a light background)
```
```css
#title { color: #1b1f2a; font: 700 6vh/1 "Segoe UI", "Helvetica Neue", Arial, sans-serif; letter-spacing: .02em; }
```
Camera: gentle orbit, 6-10 s, `outBack` pops for elements that appear. Watch out: tone mapping makes the background
read as light grey; that is deliberate. A pure white background (`0xffffff`) with exposure above 0.9 is reported by
`--qa` as blown out.

## Golden hour
Warm brown-black, a low orange key light, a teal rim for contrast, a gold hero, warm sparks, serif title.
```js
createStage({ background: 0x120c08, envIntensity: 0.35, bloom: { strength: 0.5, radius: 0.6, threshold: 1.0 } });
scene.fog = new THREE.FogExp2(0x1a1009, 0.05);                                    // exposure 1.0, fov 35
hero:  MeshPhysicalMaterial({ color: 0xd4a25a, metalness: 1, roughness: 0.3, clearcoat: 0.5 })
floor: MeshStandardMaterial({ color: 0x140d08, metalness: 0.4, roughness: 0.45 })
rings: glow(0xffb070, 3)
key:   DirectionalLight(0xffb070, 2.4) low and to the side, position (6, 2, 3)
rims:  PointLight(0x2fb6c4, 40), PointLight(0xff7a3c, 30)
dust:  0xffc890, opacity 0.7, AdditiveBlending
```
```css
#title { color: #fff3e0; font: 400 6vh/1 Georgia, "Times New Roman", serif; letter-spacing: .12em;
         text-shadow: 0 0 2vh rgba(255,150,60,.45); }
```
Camera: slow push-in with a low horizon, 10-15 s. Watch out: a gold hero blooms easily; keep the bloom threshold at
1.0 or above so the glow stays on the rings and sparks.

## Deep space
Blue-violet black with no floor, an iridescent hero, violet and blue glow, a dense star field.
```js
createStage({ background: 0x03020a, envIntensity: 0.2, bloom: { strength: 1.0, radius: 0.8, threshold: 0.8 } });
// no fog, no floor                                                               // exposure 1.0, fov 40
hero:  MeshPhysicalMaterial({ color: 0xbfc8ff, metalness: 0.2, roughness: 0.1, clearcoat: 1, iridescence: 1 })
rings: glow(0x8a5cff, 5), glow(0x3a7bff, 4)
key:   DirectionalLight(0xffffff, 0.8); rims: PointLight(0x8a5cff, 80), PointLight(0x3a7bff, 80)
dust:  2000 points, size 0.035, 0xc8d4ff, opacity 0.9, AdditiveBlending
```
```css
#title { color: #dfe4ff; font: 300 5.5vh/1 "Segoe UI", Arial, sans-serif; letter-spacing: .4em;
         text-shadow: 0 0 2.4vh rgba(138,92,255,.6); }
```
Camera: a slow floating orbit of about 45 degrees, 10-20 s; it loops well. Watch out: without a floor nothing
grounds the hero, so keep the camera moving slowly and the hero centred.

## Bold pop
A saturated flat background, a matte off-white hero, a hard shadow, two flat complementary accents, heavy type.
```js
createStage({ background: 0xff5a36, envIntensity: 0.6, bloom: null });
// no fog                                                                         // exposure 1.0, fov 35
scene.add(new THREE.HemisphereLight(0xffffff, 0xff8a6a, 0.8));
hero:  MeshStandardMaterial({ color: 0xfff3e6, metalness: 0, roughness: 0.5 })
floor: ShadowMaterial({ color: 0x7a1a05, opacity: 0.35 })
rings: plain colours, no glow: 0x1d1dff, 0xffd23f
key:   DirectionalLight(0xffffff, 2.5); rims: none
dust:  none
```
```css
#title { color: #fff; font: 900 8vh/1 "Arial Black", "Segoe UI", Arial, sans-serif; letter-spacing: 0; }
```
Camera: quicker cuts (shots of 1.5-2 s), `outBack` pops and bouncy scale-ins, 6-8 s; works well vertical. Watch
out: swap the background for the brand colour, but keep it saturated and darker than white, and keep the text
white or near-black for contrast.
