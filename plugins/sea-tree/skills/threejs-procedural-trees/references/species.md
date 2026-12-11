# Species

Contents: [how a species is specified](#how-a-species-is-specified) ·
[trees](#trees) · [shrubs and ground plants](#shrubs-and-ground-plants) ·
[designing a new species](#designing-a-new-species) · [adding it to the module](#adding-it-to-the-module)

Lengths are metres, angles radians. Colours are sRGB hex. The numbers below are the ones in
the module (`plants-module.md`); change them there.

## How a species is specified

A branching tree is a call to `growTree(group, spec)`:

| Field | Meaning |
|---|---|
| `bark` | one of the `BARK` materials |
| `crownY` | height of the crown's centre; crown normals and inner darkening are measured from it |
| `ceil` | optional height above which branches stop climbing (flat-topped crowns) |
| `trunk` | `len`, `r` (base radius), `steps`, `wobble`, `up` (straightens it), `gnarl`, `flare`, `roots`, `twist`, `taper` (end radius / base radius), `lean` |
| `levels[]` | one row per branching level, described below |
| `foliage` | `geo`, `mat`, `from` (first level that carries sprigs), `per[]` (sprigs per branch at each such level), `span[]` (fraction of the branch left bare from its base), `size [min, max]`, `mix {tan, rnd, out, y}`, optional `hang` |

Each `levels[]` row:

| Field | Meaning |
|---|---|
| `end` | forks at the parent's tip |
| `leader` | the first fork continues the parent in the same tube, at a shallow angle |
| `side`, `from`, `to` | side shoots, and the stretch of the parent they leave from |
| `whorl` | side shoots per ring (conifers); omit for a spiral |
| `angle` | angle from the parent's direction |
| `len`, `lenTip` | length; `lenTip` scales it for shoots near the parent's tip (1 = same, 0.1 = cone) |
| `r` | radius as a fraction of the parent's |
| `steps`, `wobble`, `up`, `droop`, `minY` | path shape: random wander, upward bias, sag that grows toward the tip, and the steepest allowed descent |

`mix` sets a sprig's direction: `tan` along the branch, `rnd` random, `out` away from the crown
centre, `y` up (positive) or hanging (negative).

## Trees

**Olive.** Twisted trunk 1.35 m, radius 0.27, strong ridges and five buttress roots. Levels:
4 forks (leader) at 0.85, then 3 forks plus 2 side shoots, then 4 forks plus 2 side shoots.
Sprigs on the two outer levels, 34 to 40 per branch, size 0.22 to 0.37, slightly drooping
(`y -0.18`). Narrow opposite leaves, silver underneath (back `#d3dac6`, mix 0.8). Airy: you should
see sky through it.

**Oak.** Massive trunk 2.1 m, radius 0.36. Wide forks (0.9) with side shoots on the main limbs so
the crown spreads sideways. Broad alternate leaves, dark (`#2a4f24` to `#4a7a30`), dense
(14 to 30 per branch, size 0.3 to 0.46). A closed dome.

**Birch.** A single slender trunk to the top (8 m, radius 0.14, tapering to almost nothing) with
20 thin side branches that rise and then sag (`droop 0.22`), each carrying short hanging twigs.
Small pointed leaves, light yellow-green, strongly fluttering, hanging (`y -0.45`). White bark
with dark horizontal scars.

**Weeping willow.** Short thick trunk, spreading limbs, then twigs that turn down hard
(`droop 0.8`, `minY -0.95`). Foliage uses `hang: 6`: each sprig is the first of a chain of strands
hanging one below the other, which makes the curtains. Stops 0.35 m above the ground.

**Stone (umbrella) pine.** Tall bare trunk (6.4 m) with a lean, then six heavy limbs at a wide
angle (1.05). `ceil` flattens the top. Needle tufts pointing up and out (`y 0.3`). Red-brown
plated bark.

**Spruce.** A straight leader (9.5 m) with 45 branches in whorls of five, nearly horizontal
(1.5), shortening to a tenth of their length at the top (`lenTip 0.1`), each with eleven side
twigs. Sprays lie along the branch (`tan 0.9`). The cone comes from `lenTip`, not from an
envelope.

**Italian cypress.** No visible branching. About 3200 fans for a 6 m tree on a column envelope
`R * (1 - t)^0.45`, pointing up, most near the surface and some inside, over a near-black core.
Two low-frequency lumps keep it from being a perfect solid of revolution.

**Date palm.** A tube of nearly constant girth with a slight curve and ringed bark, a swollen
crown base, and a `rosette` of about 30 fronds 2.6 to 3.4 m long: upright in the centre, sweeping
past horizontal at the outside (tilt 0.15 to 2.0). The frond's own geometry arches.

## Shrubs and ground plants

**Boxwood.** A sphere shell of small waxy leaves, foliage all the way round (`full`), mostly near
the surface (`shell 0.75`), over a dark core slightly smaller than the shell. For a hedge, use a
box-shaped shell instead of a sphere and keep the density.

**Lavender.** A `rosette` of 170 stems fanning from upright to 1.15. Each stem has grey leaves
low down and a purple spike at the top third.

**Bougainvillea.** Five thin arching stems, then two shells over the same volume: green leaves and
magenta bracts in threes. Bracts are the most translucent material (0.55); they should glow.

**Agave.** A `rosette` of 26 thick gutter-shaped blades, blue-grey, waxy (roughness 0.35), almost
no movement.

**Fern.** A `rosette` of 16 arching fronds with tapering pinnae.

**Grass.** Tufts of eleven arching blades scattered in a disc. Straw tips by default, `lush` for
green. No shadow casting: there are many and their shadows add little.

**Flowers.** Three flower sprigs (daisy, poppy, cornflower: a stem, two leaves, a ring of petals
and a centre) scattered through lush grass.

## Designing a new species

Work from the outside in, and look at a photograph of the plant first.

1. **Silhouette.** Describe it as a function of height. Poplar: a column wider than cypress with a
   ragged edge. Umbrella acacia: a flat disc on a forked trunk. Fir: a cone with upturned tips.
   Palm: no branches at all.
2. **Leader or forks.** If one trunk runs to the top (conifers, birch, poplar), use `side` shoots
   and no `end` forks on level 1, and get the outline from `lenTip`. If the trunk divides (olive,
   oak, acacia), use `end` with `leader: true`.
3. **Sprig.** Needles: many thin leaves around the twig (tuft) or along it (comb). Compound
   leaves: leaflets in a row on both sides. Large leaves (fig, plane, banana): fewer, bigger, more
   fold, and far lower sprig counts.
4. **Attitude.** Do the leaves reach up (pine), lie flat (beech), or hang (willow, birch,
   eucalyptus)? Set `mix.y` accordingly. This single number changes the character of a tree more
   than its colour does.
5. **Density.** Start sparse and add until gaps are small but present. A real crown is roughly a
   third sky. Conifers are the exception: if you can see the skeleton, add sprays.
6. **Colour.** Take it from the photograph. Foliage is darker and less saturated than you expect;
   pure green looks like plastic. Vary each sprig by 10 to 15 percent.
7. **Bark.** Pick the type by what you see from ten metres: vertical furrows, horizontal marks,
   plates, or rings.
8. **Compare with the photograph at two distances.** Fix the silhouette first, the sprig second,
   colour last.

## Adding it to the module

1. Add the sprig to `SPRIG` (a function returning a built `Geo`).
2. Add or reuse a foliage preset in `F` and a bark preset in `BARK`.
3. Add a function to `species` that calls `growTree`, `blob` or `rosette` on the group it is given.
4. Add it to the gallery's `LAYOUT` and look at it close and far.
