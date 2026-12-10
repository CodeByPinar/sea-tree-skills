# sea-tree-skills

Claude için iki Three.js skill'i: gerçekçi deniz ve gerçek yapraklı ağaçlar.
Two Three.js skills for Claude: realistic sea water and trees with real leaves.

[Türkçe](#türkçe) · [English](#english)

---

## Türkçe

Bu depo, Claude'a Three.js sahnelerinde gerçekçi su ve bitki örtüsü kurmayı öğreten iki skill
içerir. Skill, Claude'un ihtiyaç duyduğunda kendiliğinden okuduğu bir yönerge klasörüdür; kurduktan
sonra "sahneme deniz ekle" ya da "şu ağaçlar koni gibi duruyor" demeniz yeterlidir.

| Skill | Ne yapar |
|---|---|
| `threejs-realistic-sea` | Tek bir düz panelde deniz, göl, havuz ya da lagün. Dibi görünen berrak su, kırılma titremesi, kostik ışık oyunu, derinlikle koyulaşan renk, gerçek zamanlı yansıma, güneş yolu, dalgayla sallanan yüzen nesneler. |
| `threejs-procedural-trees` | Dokusuz ve modelsiz, tamamen koddan ağaç ve bitki. Gerçek dal yapısı, işlemsel kabuk, on binlerce tek tek yaprak, hacimli gölgelenme, yaprakların içinden geçen ışık, rüzgâr. Hazır modülde on beş tür var: zeytin, meşe, huş, salkım söğüt, fıstık çamı, ladin, selvi, hurma; şimşir, lavanta, begonvil, agav, eğrelti, çim, kır çiçekleri. |

Her skill şunları içerir:

- `SKILL.md`: yöntemin özü ve hangi sırayla kurulacağı.
- `references/`: ayrıntılar ve bilinen tuzaklar. Claude yalnızca gerektiğinde okur.
- `assets/`: çalışan örnekler. Deniz için tek dosyalık bir başlangıç sayfası; bitkiler için yeniden kullanılabilir bir modül (`plants.js`) ve tüm türleri yan yana gösteren bir galeri.
- `evals/`: skill'in işe yarayıp yaramadığını ölçen test senaryoları.

### Kurulum

**Claude Code, eklenti olarak (önerilen).**

```
/plugin marketplace add CodeByPinar/sea-tree-skills
/plugin install sea-tree@sea-tree-skills
```

**Claude Code, elle.** İstediğiniz skill klasörünü kopyalayın:

- Tüm projeleriniz için: `~/.claude/skills/threejs-realistic-sea/`
- Tek proje için: `<proje>/.claude/skills/threejs-realistic-sea/`

**claude.ai ve masaüstü uygulaması.** Customize > Plugins > Add > Add marketplace yolunu izleyip
`CodeByPinar/sea-tree-skills` yazın.

### Örnekleri denemek

`assets/` içindeki sayfalar Three.js'i CDN'den yükler, bu yüzden bir yerel sunucu üzerinden açın:

```
python -m http.server 8000
```

Ardından tarayıcıda:

- `http://localhost:8000/skills/threejs-realistic-sea/assets/sea-starter.html`
- `http://localhost:8000/skills/threejs-procedural-trees/assets/plant-gallery.html`

Deniz örneğinde 1, 2 ve 3 tuşları tam görüntü, yalnız su altı katmanı ve yalnız yüzey katmanı
arasında geçiş yapar. Bitki galerisinde üstteki düğmeler kamerayı seçilen türe götürür.

Bitki modülünü kendi sahnenizde kullanmak için:

```js
import { createPlantKit } from './plants.js';
const kit = createPlantKit({ scene, sunDir, sunColor });
kit.plant('olive', 0, 0);
kit.plant('cypress', 4, -2, { height: 8 });
// her karede:
kit.update(dt);
```

### Sınırlar

- Yöntemler Three.js r160 ile yazıldı ve denendi. Gölge haritasının elle okunması ve shader
  parçalarının adları sürüme bağlıdır; başka sürümde uyarlama gerekebilir.
- Deniz yöntemi sakin ve orta dalgalı, yukarıdan bakılan su içindir. Fırtına denizi, kırılan dalga
  ve su altı kamerası kapsam dışıdır.
- Örnekler masaüstü bir ekran kartında denendi. Telefonlarda denenmedi.

### Katkı

Yeni bir tür (akasya, kavak, incir), yeni bir su tipi (nehir, bataklık) ya da bir tuzak ve çözümü
eklemek isterseniz çekme isteği açın. Neyin nereye gireceği, kalite çıtası ve skill'leri daha geniş
Claude ekosistemine taşımanın yolları [CONTRIBUTING.md](CONTRIBUTING.md) içinde.

Lisans: MIT.

---

## English

This repository holds two skills that teach Claude to build realistic water and vegetation in
Three.js scenes. A skill is a folder of instructions Claude reads on its own when a task calls for
it; once installed, just ask for "a sea in my scene" or say "these trees look like cones".

| Skill | What it does |
|---|---|
| `threejs-realistic-sea` | Sea, lake, pool or lagoon on one flat plane. Clear water with a visible bottom, refraction shimmer, caustics, depth colour, live reflections, a sun road, floating objects that ride the waves. |
| `threejs-procedural-trees` | Trees and plants from code alone, no textures or models. Real branch structure, procedural bark, tens of thousands of individual leaves, volumetric shading, light through foliage, wind. The bundled module has fifteen species: olive, oak, birch, weeping willow, stone pine, spruce, cypress, date palm; boxwood, lavender, bougainvillea, agave, fern, grass, wildflowers. |

Each skill contains:

- `SKILL.md`: the core of the method and the order to build it in.
- `references/`: details and known traps, read only when needed.
- `assets/`: working examples. A single-file starter page for the sea; for plants, a reusable module (`plants.js`) and a gallery showing every species side by side.
- `evals/`: test cases that measure whether the skill helps.

### Install

**Claude Code, as a plugin (recommended).**

```
/plugin marketplace add CodeByPinar/sea-tree-skills
/plugin install sea-tree@sea-tree-skills
```

**Claude Code, by hand.** Copy the skill folder you want:

- For all your projects: `~/.claude/skills/threejs-realistic-sea/`
- For one project: `<project>/.claude/skills/threejs-realistic-sea/`

**claude.ai and the desktop app.** Go to Customize > Plugins > Add > Add marketplace and enter
`CodeByPinar/sea-tree-skills`.

### Try the starters

The pages in `assets/` load Three.js from a CDN, so serve them locally:

```
python -m http.server 8000
```

Then open:

- `http://localhost:8000/skills/threejs-realistic-sea/assets/sea-starter.html`
- `http://localhost:8000/skills/threejs-procedural-trees/assets/plant-gallery.html`

In the sea starter, keys 1, 2 and 3 switch between the full image, the underwater layer alone and
the surface layer alone. In the plant gallery, the buttons at the top fly the camera to a species.

To use the plant module in your own scene:

```js
import { createPlantKit } from './plants.js';
const kit = createPlantKit({ scene, sunDir, sunColor });
kit.plant('olive', 0, 0);
kit.plant('cypress', 4, -2, { height: 8 });
// every frame:
kit.update(dt);
```

### Limits

- The methods were written and tested against Three.js r160. The hand-read shadow map and the
  shader chunk names depend on the version; other versions may need adapting.
- The sea method is for calm to moderate water seen from above. Storm seas, breaking waves and
  underwater cameras are out of scope.
- The starters were tested on a desktop GPU. They were not tested on phones.

### Run the test cases

With Claude Code 2.1.269 or later, from a skill folder:

```
claude plugin eval . --allow-tools Write,Edit,Bash
```

This runs each case with and without the skill and reports the difference. These are real, billed
model runs.

### Contributing

Pull requests are welcome for new species (acacia, poplar, fig), new kinds of water (river, marsh),
or a trap and its fix. What goes where, the quality bar, and the routes for taking the skills to
the wider Claude ecosystem are in [CONTRIBUTING.md](CONTRIBUTING.md).

License: MIT.
