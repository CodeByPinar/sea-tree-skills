# sea-tree-skills

Claude'a Three.js'te gerçekçi su ve bitki örtüsü kurmayı öğreten iki skill. Her şey koddan üretilir:
doku yok, model dosyası yok, simülasyon yok.

[English](README.md) · **Türkçe**

![Taş köprülü, palmiye adalı, yel değirmenli ve su üstü evli bir lagün; tamamı gerçek zamanlı çiziliyor](docs/images/showcase-lagoon.jpg)

<sub>Bu yöntemlerin geliştirildiği sahne, tarayıcıda gerçek zamanlı çalışırken. Sahnenin kendisi bu
depoda yok; ayrıntı için [Görüntüler neyi gösteriyor](#görüntüler-neyi-gösteriyor) bölümüne bakın.</sub>

## İçindekiler

- [Bu nedir](#bu-nedir)
- [Skill 1: düz panelde gerçekçi deniz](#skill-1-düz-panelde-gerçekçi-deniz)
- [Skill 2: koddan ağaç ve bitki](#skill-2-koddan-ağaç-ve-bitki)
- [Kurulum](#kurulum)
- [Kullanım](#kullanım)
- [Örnekleri çalıştırmak](#örnekleri-çalıştırmak)
- [Performans](#performans)
- [Depo yapısı](#depo-yapısı)
- [Test senaryoları](#test-senaryoları)
- [Sınırlar](#sınırlar)
- [Görüntüler neyi gösteriyor](#görüntüler-neyi-gösteriyor)
- [Katkı](#katkı)
- [Gizlilik](#gizlilik)

## Bu nedir

Skill, Claude'un bir iş gerektirdiğinde kendiliğinden okuduğu bir yönerge klasörüdür. Kurduktan sonra
hiçbir şey çağırmazsınız: "sahneme deniz ekle" ya da "şu ağaçlar koni gibi duruyor" demeniz yeter.
Claude uygun skill'i açar, içindeki çalışan örnekten başlar ve kurulum sırasını izler.

| Skill | Claude ne kurmayı öğrenir |
|---|---|
| [`threejs-realistic-sea`](plugins/sea-tree/skills/threejs-realistic-sea/SKILL.md) | Tek bir düz panelde deniz, göl, havuz ya da lagün: dibi görünen berrak su, kırılma titremesi, kostik ışık oyunu, derinlikle koyulaşan renk, gerçek zamanlı yansıma, güneş yolu, dalgayla sallanan yüzen nesneler. |
| [`threejs-procedural-trees`](plugins/sea-tree/skills/threejs-procedural-trees/SKILL.md) | Gerçek dal yapılı, işlemsel kabuklu, on binlerce tek tek yapraklı ağaç ve bitkiler; hacimli gölgelenme, yaprakların içinden geçen ışık ve rüzgâr. On beş türlük hazır bir modülle gelir. |

Her skill şunları içerir:

- `SKILL.md`: yöntemin özü, kurulum sırası ve sonucun nasıl denetleneceği.
- `references/`: ayrıntılar ve bilinen tuzakların tablosu (belirti, neden, çözüm). Claude bunları
  yalnızca gerektiğinde okur.
- Üzerine kurulacak çalışan kod; `references/` içine kod bloğu olarak gömülüdür. Aynı dosyalar
  çalıştırılabilir hâlde [`examples/`](examples/) klasöründe durur.

## Skill 1: düz panelde gerçekçi deniz

İnandırıcı su için dalgalı bir ağ gerekmez. Gözün "su" diye okuduğu şey, bakış açısına göre karışan
iki görüntüdür ve ikisi de tek bir düz panelde, tek bir fragment shader ile çizilebilir.

<table>
<tr>
<td width="33%"><img src="docs/images/layers-underwater.jpg" alt="Yalnız su altı katmanı: dip, mozaik ve gölgeler; yansıma yok"><br><sub><b>Yalnız su altı katmanı.</b> Aşağı bakınca gördüğünüz: dalgaların büktüğü, derinliğin renklendirdiği dip; üstünde kostikler ve gerçek gölgeler.</sub></td>
<td width="33%"><img src="docs/images/layers-surface.jpg" alt="Yalnız yüzey katmanı: köprünün yansıdığı koyu bir ayna ve güneş pırıltısı"><br><sub><b>Yalnız yüzey katmanı.</b> Yandan bakınca gördüğünüz: göğün ve suyun üstündeki her şeyin aynası, bir de güneşin pırıltısı.</sub></td>
<td width="33%"><img src="docs/images/layers-full.jpg" alt="İki katmanın karışımı: bitmiş su"><br><sub><b>Fresnel ile karışım.</b> Dik bakışta çoğunlukla ilk katman, sıyıran bakışta çoğunlukla ikincisi görünür.</sub></td>
</tr>
</table>

### Skill'in öğrettiği sekiz kural

1. **Tek dalga tablosu; shader da JavaScript de aynısını okur.** Shader yüzey normalini, JavaScript
   teknelerin inip kalkmasını bundan hesaplar. İkisi ayrışırsa tekneler dalganın üstünde kayar.
2. **Pikselin çözemediğini söndür, söndürdüğünü pürüz olarak sakla.** Pikselden küçük dalgalar
   söndürülür, atılan enerji pürüzlülüğe dönüşür. Uzak suyu ufkun kusursuz aynası olmaktan çıkarıp
   koyu ve dokulu yapan budur.
3. **Su altı katmanı çizim değil, matematiktir.** Bakış ışını kırılır; bir dip yükseklik fonksiyonu
   ve bir kutu listesiyle kesiştirilir. Böylece gerçek paralaks elde edilir, kenarlarda bulaşma olmaz.
4. **Derinlik rengi soğurmadan gelir.** Işık, yolunun tamamı boyunca renk kanalı başına zayıflatılır:
   sığ kum açık kalır, iki metre turkuaz, on metre mavi olur.
5. **Kostikler aynı dalgalardan gelir.** Dalga toplamının eğriliğinden hesaplandıkları için yüzeyle
   her zaman uyumludur.
6. **Dip, gerçek gölge haritasını okur.** Köprüler ve tekneler dibe gölge düşürür.
7. **Yüzey, düzlemsel yansıma artı fiziksel pırıltıdır.** Güneş yolu bir `pow()` parlaması değil,
   dalga eğimi dağılımıdır.
8. **Yüzen nesneler JavaScript'teki dalga toplamını kullanır.** Yalnız derinlik yazan bir kapak,
   açık teknelerin içine su çizilmesini önler.

<table>
<tr>
<td width="50%"><img src="docs/images/showcase-sun-road.jpg" alt="Lagünde güneşe doğru alçak bakış: parlayan güneş yolu ve bağlı bir sandal"><br><sub>Suyun hemen üstünden: güneş yolu ve köprünün yansıması.</sub></td>
<td width="50%"><img src="docs/images/showcase-atoll.jpg" alt="Atolün tamamı yukarıdan: açık renkli lagün, resif halkası ve koyu mavi okyanus"><br><sub>Soğurmayla derinlik rengi: açık kum, turkuaz lagün, resifin ötesinde lacivert.</sub></td>
</tr>
</table>

### Birlikte gelenler

[`sea-starter.html`](examples/sea-starter.html), bütün parçaların
birbirine bağlandığı yaklaşık 330 satırlık tek bir sayfadır: dalga tablosu, analitik dip, soğurma,
kostikler, gölge okuma, ayna geçişi, pürüzlülük, güneş pırıltısı ve yüzen bir sandık. Skill'in içinde
[`starter-page.md`](plugins/sea-tree/skills/threejs-realistic-sea/references/starter-page.md)
belgesine kod bloğu olarak gömülüdür; Claude'a boş dosyadan başlamak yerine bunu dosya olarak
kaydedip büyütmesi söylenir.

<table>
<tr>
<td width="50%"><img src="docs/images/sea-starter.jpg" alt="Başlangıç sayfası: bir iskele, yüzen bir sandık ve berrak suyun altında damalı bir dip parçası"><br><sub>Başlangıç sayfası, depodaki hâliyle.</sub></td>
<td width="25%"><img src="docs/images/sea-starter-underwater.jpg" alt="Başlangıç sayfası, yalnız su altı katmanı"><br><sub><kbd>2</kbd> tuşu: su altı katmanı.</sub></td>
<td width="25%"><img src="docs/images/sea-starter-surface.jpg" alt="Başlangıç sayfası, yalnız yüzey katmanı"><br><sub><kbd>3</kbd> tuşu: yüzey katmanı.</sub></td>
</tr>
</table>

Başvuru belgeleri (İngilizce): [dalgalar](plugins/sea-tree/skills/threejs-realistic-sea/references/waves.md),
[su altı katmanı](plugins/sea-tree/skills/threejs-realistic-sea/references/underwater-layer.md),
[yüzey katmanı](plugins/sea-tree/skills/threejs-realistic-sea/references/surface-layer.md),
[tuzaklar](plugins/sea-tree/skills/threejs-realistic-sea/references/pitfalls.md).

## Skill 2: koddan ağaç ve bitki

![Yan yana on beş bitki: sekiz ağaç, yedi çalı ve yer bitkisi](docs/images/plants-all.jpg)

Silindir üstünde bir koni, yer tutucu gibi durur. Skill bunu çözen tek bir fikri öğretir: küçük bir
**sürgünü** (on kadar yaprak taşıyan bir dalcık) gerçek geometri olarak kur ve `InstancedMesh` ile
binlerce kopyasını yerleştir. Bu fikrin çevresine şunları ekler:

- **Yapı.** Dallar özyinelemeli büyür ve incelen borular olarak kaplanır. Gövde ana dalına tek boru
  olarak akar, yan dallar ana dalın içinden başlar, kök boğazı loblu payandalar ve köklerle yere
  tutunur.
- **Kabuk.** Her dalın çevresinde bir silindir üzerinde örneklenen işlemsel renk ve kabartı. Desenin
  dikiş yeri olmaz ve dal büküldükçe onu izler. Dört tip var: yivli, huş, plakalı ve halkalı.
- **Hacim.** Her sürgün, tacın merkezinden kendisine doğru yönü saklar. Yaprak normalleri bu yöne
  doğru karıştırılır, içteki sürgünler koyulaştırılır, güneş arkadayken yapraklar ışığı geçirir.
- **Her geçişte rüzgâr.** Yapraklar ve dallar aynı fonksiyonla eğilir; hem renk hem gölge geçişinde.
  Böylece dallar yapraklarıyla, gölgeler de ikisiyle birlikte oynar.

### On beş tür

Her görüntünün altındaki ad, `kit.plant()` çağrısına verdiğiniz addır.

<table>
<tr>
<td width="25%"><img src="docs/images/tree-olive.jpg" alt="Zeytin ağacı"><br><sub><code>olive</code> · zeytin</sub></td>
<td width="25%"><img src="docs/images/tree-oak.jpg" alt="Meşe ağacı"><br><sub><code>oak</code> · meşe</sub></td>
<td width="25%"><img src="docs/images/tree-birch.jpg" alt="Huş ağacı"><br><sub><code>birch</code> · huş</sub></td>
<td width="25%"><img src="docs/images/tree-willow.jpg" alt="Salkım söğüt"><br><sub><code>willow</code> · salkım söğüt</sub></td>
</tr>
<tr>
<td><img src="docs/images/tree-stone-pine.jpg" alt="Fıstık çamı"><br><sub><code>stonePine</code> · fıstık çamı</sub></td>
<td><img src="docs/images/tree-spruce.jpg" alt="Ladin"><br><sub><code>spruce</code> · ladin</sub></td>
<td><img src="docs/images/tree-cypress.jpg" alt="Selvi"><br><sub><code>cypress</code> · selvi</sub></td>
<td><img src="docs/images/tree-date-palm.jpg" alt="Hurma"><br><sub><code>datePalm</code> · hurma</sub></td>
</tr>
</table>

<table>
<tr>
<td width="14%"><img src="docs/images/plant-boxwood.jpg" alt="Budanmış şimşir"><br><sub><code>boxwood</code> · şimşir</sub></td>
<td width="14%"><img src="docs/images/plant-lavender.jpg" alt="Lavanta"><br><sub><code>lavender</code> · lavanta</sub></td>
<td width="14%"><img src="docs/images/plant-bougainvillea.jpg" alt="Begonvil"><br><sub><code>bougainvillea</code> · begonvil</sub></td>
<td width="14%"><img src="docs/images/plant-agave.jpg" alt="Agav"><br><sub><code>agave</code> · agav</sub></td>
<td width="14%"><img src="docs/images/plant-fern.jpg" alt="Eğrelti otu"><br><sub><code>fern</code> · eğrelti</sub></td>
<td width="14%"><img src="docs/images/plant-grass.jpg" alt="Çim öbekleri"><br><sub><code>grass</code> · çim</sub></td>
<td width="14%"><img src="docs/images/plant-flowers.jpg" alt="Kır çiçekleri: papatya, gelincik ve peygamber çiçeği"><br><sub><code>flowers</code> · kır çiçekleri</sub></td>
</tr>
</table>

<img src="docs/images/bark-olive.jpg" alt="Zeytin gövdesine yakın bakış: yivli kabuk, dallarına akan gövde, yere tutunan kökler" width="60%">

<sub>Gövdeye yakından: kabartılı yivli kabuk, dallarına akan gövde, yerle buluşan kökler.</sub>

### Modül

[`plants.js`](examples/plants.js), yaklaşık 680 satırlık bir ES
modülüdür (Three.js r160). Skill'in içinde
[`plants-module.md`](plugins/sea-tree/skills/threejs-procedural-trees/references/plants-module.md)
belgesine kod bloğu olarak gömülüdür. Claude olmadan da kullanabilirsiniz:

```js
import { createPlantKit } from './plants.js';

const kit = createPlantKit({ scene, sunDir, sunColor });   // sunColor = ışık rengi * şiddet / PI
kit.plant('olive', 0, 0);                                  // bir THREE.Group döndürür
kit.plant('cypress', 4, -2, { height: 8 });
kit.plant('lavender', 1.5, 2);

function frame(dt) {
  kit.update(dt);                                          // rüzgârı ilerletir
  renderer.render(scene, camera);
}
```

| `createPlantKit` seçeneği | Varsayılan | Anlamı |
|---|---|---|
| `scene` | zorunlu | Bitkilerin ekleneceği sahne. |
| `sunDir`, `sunColor` | zorunlu | Güneşe doğru yön ve güneşin rengi; ışık geçirgenliği için kullanılır. |
| `quality` | `1` | Yaprak sayılarını ölçekler. Küçük ekranlarda ya da uzaktaki bitkilerde düşürün. |
| `wind` | `1` | Rüzgâr gücü. |
| `seed` | sabit | Rastgele sayıların tohumu; sahne her açılışta aynı çıkar. |

`kit.plant(ad, x, z, secenekler)` her türde `y` ve `yaw` kabul eder; türe göre `scale`, `height`,
`radius` ya da `count` gibi boyut seçenekleri de vardır.
[`species.md`](plugins/sea-tree/skills/threejs-procedural-trees/references/species.md) her türü anlatır. `kit.species`
ad listesidir; `kit.builders` ise listede olmayan bir türü eklemek için kurucuları açar.

Başvuru belgeleri (İngilizce): [türler](plugins/sea-tree/skills/threejs-procedural-trees/references/species.md),
[dallar ve kabuk](plugins/sea-tree/skills/threejs-procedural-trees/references/branches-and-bark.md),
[yaprak malzemesi](plugins/sea-tree/skills/threejs-procedural-trees/references/foliage-material.md).

## Kurulum

**Claude Code, eklenti olarak (önerilen).** Şunları Claude Code'un içinde yazın:

```
/plugin install sea-tree --marketplace CodeByPinar/sea-tree-skills
```

Bu tek satır Claude Code 2.1.275 ya da sonrasını ister. Daha eski sürümlerde iki adım kullanın:

```
/plugin marketplace add CodeByPinar/sea-tree-skills
/plugin install sea-tree@sea-tree-skills
```

**Claude Code, elle.** İstediğiniz skill klasörünü kopyalayın:

- Kaynak: bu depodaki `plugins/sea-tree/skills/threejs-realistic-sea/`
- Tüm projeleriniz için hedef: `~/.claude/skills/threejs-realistic-sea/`
- Tek proje için hedef: `<proje>/.claude/skills/threejs-realistic-sea/`

**claude.ai ve masaüstü uygulaması, skill dosyası olarak.** İstediğiniz skill'in dosyasını indirin
ve Claude'da skill'lerinizi yönettiğiniz yerden yükleyin. Özel skill yükleyebilmek planınıza ve bir
kuruluştaysanız yöneticinizin iznine bağlıdır.

- [`threejs-realistic-sea.skill`](https://github.com/CodeByPinar/sea-tree-skills/releases/latest/download/threejs-realistic-sea.skill)
- [`threejs-procedural-trees.skill`](https://github.com/CodeByPinar/sea-tree-skills/releases/latest/download/threejs-procedural-trees.skill)

Her dosya, skill klasörünün zip hâlidir (yönerge ve başvuru belgeleri; çalışan kod belgelerin
içine gömülüdür, test senaryoları dahil değildir). Tüm sürümler [sürümler sayfasında](https://github.com/CodeByPinar/sea-tree-skills/releases).

**claude.ai ve masaüstü uygulaması, pazar yeri olarak.** Customize > Plugins > Add > Add marketplace
yolunu izleyip `CodeByPinar/sea-tree-skills` yazın.

## Kullanım

Çağrılacak bir komut yok. Ne istediğinizi anlatın; uygun olduğunda Claude skill'i kendisi açar.
Skill metinleri İngilizce, ama isteği Türkçe yazabilirsiniz. Şu tür istekler onları tetikler:

- "Three.js sahneme berrak bir lagün ekle. Kumu ve iskelenin ayaklarını suyun altında görmek istiyorum."
- "Suyum ufukta ayna gibi duruyor, güneş parlaması da beyaz bir leke. Düzelt."
- "Sandal sabit yükseklikte durmasın, dalgayla inip kalksın."
- "Bu koni ağaçları gerçek bir zeytin ağacıyla değiştir. Doku ve model dosyası olmasın."
- "Bir Akdeniz bahçesi dik: selvi, zeytin, lavanta, biraz agav."
- "Yapraklar oynuyor ama ağaçların gölgesi yerinde duruyor."

## Örnekleri çalıştırmak

`examples/` içindeki sayfalar Three.js'i CDN'den yükler; bu yüzden yerel bir sunucu ve internet
bağlantısı gerekir:

```
python -m http.server 8000
```

Ardından tarayıcıda:

- `http://localhost:8000/examples/sea-starter.html`
- `http://localhost:8000/examples/plant-gallery.html`

Deniz örneğinde <kbd>1</kbd>, <kbd>2</kbd> ve <kbd>3</kbd> tuşları tam görüntü, yalnız su altı
katmanı ve yalnız yüzey katmanı arasında geçiş yapar. Bitki galerisinde üstteki düğmeler kamerayı
seçilen türe götürür.

## Performans

RTX 5060 ekran kartlı tek bir masaüstü makinede, Chromium tabanlı bir tarayıcıda ölçüldü:

| Sahne | Yük | Kare süresi |
|---|---|---|
| Bitki galerisi, on beş bitkinin tamamı, gölgelerle | yaklaşık 1,2 milyon üçgen | yaklaşık 2 ms |
| Görüntülerdeki lagün sahnesinin tamamı | su, ayna geçişi, gölgeler, bulutlar, bitki örtüsü | yaklaşık 1950 × 1300'de 8-10 ms |

Telefonlarda ya da tümleşik ekran kartlarında hiçbir ölçüm yapılmadı. Yapraklar her geçişte bir kez
çizilir: gölgeli bir sahne onları iki kez, düzlemsel yansımalı bir sahne üç kez çizer. Ağaç skill'i
Claude'a bütçeyi buna göre yapmasını söyler.

## Depo yapısı

```
sea-tree-skills/
├── .claude-plugin/              pazar yeri tanımı
├── plugins/sea-tree/            eklenti: yalnız Markdown ve bir simge
│   ├── .claude-plugin/          plugin.json, icon.png
│   └── skills/
│       ├── threejs-realistic-sea/
│       │   ├── SKILL.md
│       │   └── references/      dalgalar, su altı katmanı, yüzey katmanı, tuzaklar, başlangıç sayfası
│       └── threejs-procedural-trees/
│           ├── SKILL.md
│           └── references/      türler, dallar ve kabuk, yaprak malzemesi, modül
├── evals/                       test senaryoları: deniz için 2, ağaç için 3
├── examples/                    çalışan kod: sea-starter.html, plants.js, plant-gallery.html
├── tools/                       embed_examples.py: examples/ içeriğini başvuru belgelerine kopyalar
├── docs/images/                 bu README'deki görüntüler
├── CONTRIBUTING.md
└── LICENSE
```

## Test senaryoları

Her skill'in test senaryoları deponun kökündeki `evals/` klasöründedir: bir istek, iyi sonucun
tarifi ve her denetim için bir değerlendirme dosyası. Eklenti klasörünün dışında tutulurlar, çünkü
Claude dizini bir eklentinin içinde test ayarlarını kabul etmez.

`claude plugin eval` senaryoları eklentinin içinde arar; bu yüzden önce bir skill'in senaryolarını
içeri kopyalayın. Claude Code 2.1.269 ya da sonrasıyla, deponun kökünden:

```
cp -r evals/threejs-realistic-sea plugins/sea-tree/evals
claude plugin eval plugins/sea-tree --allow-tools Write,Edit,Bash
```

Bu komut her senaryoyu eklentiyle ve eklenti olmadan çalıştırıp farkı raporlar. Bunlar gerçek,
faturalanan model çalıştırmalarıdır. Kopyalanan klasörü git yok sayar. Bu depoda henüz kayıtlı bir
sonuç yok; yani skill'lerin Claude'un çıktısını ne kadar iyileştirdiği ölçülmedi.

## Sınırlar

- Yöntemler Three.js r160 ile yazıldı ve denendi. Gölge haritasının elle okunması ve shader
  parçalarının adları sürüme bağlıdır; başka sürümde uyarlama gerekebilir.
- Deniz yöntemi sakin ve orta dalgalı, yukarıdan bakılan su içindir. Fırtına denizi, kırılan dalga
  ve suyun altına inen kamera kapsam dışıdır. Su paneli saydam olmadığı için, yüzeyin altındaki her
  şeyin shader'a bir yükseklik fonksiyonu ya da kutu olarak tarif edilmesi gerekir.
- On beş tür var ve ağırlık Akdeniz ile ılıman kuşak bitkilerinde. Diğerlerinin araç takımıyla
  eklenmesi gerekir.
- Yalnızca masaüstü bir ekran kartında denendi.

## Görüntüler neyi gösteriyor

Lagün görüntüleri, bu yöntemlerin Claude ile tek bir uzun oturumda geliştirildiği sahneden alındı.
O sahne bu depoda yok. Bu görüntülerde su, deniz skill'indeki düz panel yöntemidir; bitki örtüsü de
ağaç skill'indeki sürgün ve örnekleme yöntemini kullanır. Taş işçiliği, tekneler, saz çatılar ve
bulutlar sahneye özgü koddur; skill'ler bunları kapsamaz.

<table>
<tr>
<td width="50%"><img src="docs/images/showcase-villa.jpg" alt="Berrak turkuaz suyun içinde duran saz çatılı bir su üstü ev"><br><sub>Kum ve resif üstünde berrak su; evin gölgesi dibe düşüyor.</sub></td>
<td width="50%"><img src="docs/images/showcase-beach.jpg" alt="Lagünden görülen ikinci su üstü ev ve iskele"><br><sub>İskele ve su çizgisindeki yansıması.</sub></td>
</tr>
</table>

Başlangıç sayfasının, on beş türün ve kabuk yakın çekiminin görüntüleri ise `examples/` içindeki
dosyalardır; depodaki hâlleriyle.

## Katkı

Yeni bir tür (akasya, kavak, incir), yeni bir su tipi (nehir, bataklık) ya da bir tuzak ve çözümü
eklemek isterseniz çekme isteği açın. Neyin nereye gireceği, kalite çıtası ve skill'leri daha geniş
Claude ekosistemine taşımanın yolları [CONTRIBUTING.md](CONTRIBUTING.md) içinde.

## Gizlilik

Eklenti yalnızca yönergelerden oluşur; hiçbir veri toplamaz, saklamaz ve göndermez. Ayrıntı: [PRIVACY.md](PRIVACY.md).

## Lisans

[MIT](LICENSE).
