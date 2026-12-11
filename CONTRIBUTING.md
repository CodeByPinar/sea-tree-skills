# Katkı rehberi · Contributing

[Türkçe](#türkçe) · [English](#english)

---

## Türkçe

Katkılar memnuniyetle karşılanır: yeni bir bitki türü, yeni bir su tipi, bir tuzak ve çözümü, daha
iyi bir açıklama ya da bir test senaryosu.

### Ne nereye girer

| Eklemek istediğiniz | Yeri |
|---|---|
| Yeni bitki türü | `examples/plants.js` içinde `SPRIG` ve `species`, galeride `LAYOUT`, `references/species.md` içinde bir paragraf |
| Yeni su davranışı (nehir, köpük, yağmur) | `plugins/sea-tree/skills/threejs-realistic-sea/references/` altında ilgili belge, gerekiyorsa `examples/sea-starter.html` |
| Yaşadığınız bir hata ve çözümü | İlgili skill'in tuzak tablosu: belirti, neden, çözüm |
| Yeni test senaryosu | Deponun kökünde `evals/<skill-adı>/<senaryo-adı>/` |

`SKILL.md` her kullanımda okunur, bu yüzden kısa kalmalıdır (500 satırın altında). Oraya yalnızca
herkesin her seferinde bilmesi gereken şeyi yazın; ayrıntı `references/` altına gider.

### Kalite çıtası

1. **Bakarak doğrulayın.** Bu depodaki her şey görseldir ve hataların çoğu konsola yazmaz.
   Değişikliğinizi tarayıcıda açın: yakından, uzaktan ve yandan ışıkta. Çekme isteğine ekran
   görüntüsü ekleyin.
2. **Nedenini yazın.** "Şunu yap" yerine "şunu yap, çünkü yoksa şöyle görünür". Skill'i okuyan
   model nedeni bilirse, tarifin kapsamadığı durumda da doğru kararı verir.
3. **Doku ve model dosyası eklemeyin.** Bu skill'lerin vaadi her şeyin koddan üretilmesidir.
4. **Three.js sürümünü sabit tutun** (şu an r160). Başka sürümde denediyseniz belirtin.
5. **Ölçmediğiniz şeyi iddia etmeyin.** "Telefonda akıcı" yazacaksanız telefonda denemiş olun.

### Biçim kuralları

Skill'ler Agent Skills belirtimine uyar:

- Klasör adı ile `SKILL.md` içindeki `name` aynı olmalıdır: küçük harf, rakam ve tire, en çok
  64 karakter.
- `description` en çok 1024 karakterdir; ne yaptığını ve ne zaman kullanılacağını söyler.
- Ön bilgide yalnızca `name`, `description`, `license`, `compatibility`, `metadata` ve
  `allowed-tools` alanları kullanılır.

**Eklenti klasörü yalnız Markdown içerir.** Claude dizini, doğrulanmamış yayıncılardan kod dosyası
kabul etmez. Bu yüzden `plugins/sea-tree/` altında yalnızca Markdown, YAML, JSON ve simge bulunur;
çalışan kod `examples/` klasöründedir ve başvuru belgelerine kod bloğu olarak gömülür.
`examples/` içinde bir şeyi değiştirdiyseniz gömülü kopyaları yenileyin:

```
python tools/embed_examples.py
```

**Dizin kelime eşleştirir.** Claude dizini, `aCrown.xyz` ya da `THREE.Group` gibi gerçek bir alan adı
uzantısıyla biten adları web adresi, `sh` gibi değişken adlarını da komut sayar ve sürümü reddeder.
Eklentiye giren her metni şu betikle denetleyin; sıfır eşleşme vermelidir:

```
python tools/check_directory_words.py
```

Göndermeden önce:

```
claude plugin validate .
```

### Daha geniş ekosisteme katkı

Bu depoyu yayınladıktan sonra iki yol var. İkisini de belgelerden okuduk, kendimiz denemedik:

- **Resmî eklenti dizini.** Üçüncü taraf eklentiler `claude.ai/directory/manage` adresinden
  gönderilir. `anthropics/claude-plugins-official` deposuna çekme isteği açmayın; README'si
  çekme isteklerinin izlenmediğini ve deponun yalnızca Anthropic'in kendi eklentilerini
  barındırdığını söylüyor.
- **`anthropics/skills` deposu.** README'si dışarıdan skill ekleyen çekme isteklerinin kabul
  edildiğini söylemiyor. Göndermeden önce bir konu (issue) açıp sorun. Oradaki örnek skill'ler
  Apache 2.0 lisanslıdır; bu depo MIT'tir.

---

## English

Contributions are welcome: a new plant species, a new kind of water, a trap and its fix, a clearer
explanation, or a test case.

### What goes where

| You want to add | Where |
|---|---|
| A plant species | `SPRIG` and `species` in `examples/plants.js`, `LAYOUT` in the gallery, a paragraph in `references/species.md` |
| A water behaviour (river, foam, rain) | the matching file under `plugins/sea-tree/skills/threejs-realistic-sea/references/`, and `examples/sea-starter.html` if needed |
| A bug you hit and its fix | the skill's trap table: symptom, cause, fix |
| A test case | `evals/<skill-name>/<case-name>/` at the repository root |

`SKILL.md` is read on every use, so it must stay short (under 500 lines). Put there only what
every user needs every time; detail goes under `references/`.

### Quality bar

1. **Verify by looking.** Everything here is visual and most mistakes do not reach the console.
   Open your change in a browser: close, far, and with side light. Attach screenshots to the pull
   request.
2. **Explain why.** Not "do this" but "do this, because otherwise it looks like that". A model
   that knows the reason makes the right call in cases the recipe does not cover.
3. **No texture or model files.** The promise of these skills is that everything comes from code.
4. **Keep the Three.js version pinned** (r160 today). Say so if you tested another.
5. **Do not claim what you did not measure.** If you write "smooth on phones", have tried a phone.

### Format rules

The skills follow the Agent Skills specification:

- The folder name and `name` in `SKILL.md` must match: lowercase letters, digits and hyphens, at
  most 64 characters.
- `description` is at most 1024 characters and says what the skill does and when to use it.
- Frontmatter uses only `name`, `description`, `license`, `compatibility`, `metadata` and
  `allowed-tools`.

**The plugin folder holds Markdown only.** The Claude directory does not accept code files from
publishers that are not verified. So `plugins/sea-tree/` contains only Markdown, YAML, JSON and the
icon; the working code lives in `examples/` and is embedded into the reference files as code
blocks. If you change anything in `examples/`, regenerate the embedded copies:

```
python tools/embed_examples.py
```

**The directory matches words.** The Claude directory reads names that end in a real top-level
domain, such as `aCrown.xyz` or `THREE.Group`, as web addresses, and variable names such as `sh` as
commands, and refuses the version. Check everything that goes into the plugin with this script; it
must report zero matches:

```
python tools/check_directory_words.py
```

Before you submit:

```
claude plugin validate .
```

### Contributing to the wider ecosystem

Once this repository is public there are two routes. We read both in the documentation and have
not tried either:

- **The official plugin directory.** Third-party plugins are submitted at
  `claude.ai/directory/manage`. Do not open a pull request on
  `anthropics/claude-plugins-official`; its README says pull requests there are not monitored and
  that the repository only hosts Anthropic's own plugins.
- **The `anthropics/skills` repository.** Its README does not say that external pull requests
  adding skills are accepted. Open an issue and ask before sending one. Its example skills are
  Apache 2.0; this repository is MIT.
