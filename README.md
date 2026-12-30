# Rattil رتّل

<div dir="rtl">

**رتّل** يحوّل تسجيل الصلاة إلى فيديوهات قرآنية. تضيف التسجيل، فيستمع إليه ويحدد السور والآيات، ويحذف التكبير والركوع والسجود، ثم تراجع أنت
النتيجة وتختار الصوت والشكل. يعمل كله على جهازك ولا يُرسل صوتك إلى أي مكان، وهو مجاني دائمًا لوجه الله.

النسخة تجريبية، وتعمل على لينكس فقط الآن.

</div>

Rattil turns a prayer recording into Quran videos. It listens, finds the surahs and ayahs, and takes out the takbirs, ruku' and sujud.
You check the result, and choose the sound and the look. Everything happens on your computer, and it is free forever.

> **Beta, for Linux only for now.** Listen to the whole result and read the text before you publish a video.
> It can miss a false start in the middle of an ayah.

![The app, with a list of video templates](docs/app.png)

## Install

    git clone https://github.com/AbdoArafh/rattil
    cd rattil
    ./setup.sh
    ./rattil

It needs Python 3.12 to 3.14 and a C++ compiler, downloads about 0.6 GB and takes about 0.7 GB of disk. The script says what is missing and
how to get it. Everything stays inside the folder, except an entry in the applications menu (`--no-menu` leaves it out). To update: `git pull`,
then `./setup.sh` again.

- **Window:** Chrome, Chromium, Brave or Edge without the tabs, or the WebKit of the system, whichever you already have. With none of them
  it opens in your web browser. `./rattil --browser` does that on purpose.
- **FFmpeg:** yours is used. One is downloaded only if yours cannot make H.264 and mp3.
- **Recordings** are kept in `recordings/`, which git ignores, so they are never uploaded by accident. `RATTIL_RECORDINGS=...` chooses another folder.

## What it does

- Finds the recited ayahs, and suggests what to keep. It asks only where it is not sure, and lets you hear each place.
- Three sounds: as recorded, without wind and with less echo, or stronger.
- 50 templates, wide for full recitations and vertical for shorts with the word highlighted.
- Hafs, Warsh, and al-Duri 'an al-Kisa'i (experimental).
- Every long step shows its progress and the time left, and can be stopped.
- Arabic and English.

## With commands or an agent

The app only runs the commands below, and both write the same files, so a recording can move between them.
[AGENTS.md](AGENTS.md) tells an AI agent how to do the work from this repository. No AI account is needed for the app.

Put a recording at `recordings/<name>/original.mp3`, then:

| Step | Command | Result |
|---|---|---|
| 1. Review | `.venv/bin/python -m tilawat review recordings/<name> --riwayah hafs` | `review.json`: what was found, what to keep, and what it is not sure of |
| 2. Plan | change `keep` and `cut` in `review.json`, then `... tilawat plan recordings/<name>` | `plan.yaml`: what to keep, and any corrections |
| 3. Build | `... tilawat build recordings/<name>` | `quran-only.mp3`, `words.json`, `ayahs.srt` |
| 4. Verify | `... tilawat verify recordings/<name>` | errors to fix and warnings to look at |
| 5. Render | `... tilawat render recordings/<name>` | `videos/full.mp4` |

`... tilawat analyze recordings/<name>` lists everything that is heard, for writing `plan.yaml` by hand.
The same recording and plan always give the same result. Never edit the built files by hand: change `plan.yaml` and build again.

## Sound

`sound` in `video.yaml`, or `--sound`, chooses the sound of the videos. `quran-only.mp3` itself never changes.

| | |
|---|---|
| `original` | as recorded |
| `clean` | without the wind and with less echo; what the app suggests |
| `strong` | takes more noise away, and can change the voice a little |

`... tilawat sound recordings/<name>` makes a 20-second sample of each.

## Videos

`video.yaml` picks the `template` and the `reciter` name to show. To check a part before the full video:
`render recordings/<name> --from 812 --to 875`, or `--still 45` for one image.

For a short vertical video, write `recordings/<name>/shorts/yusuf-86-87.yaml` and run `... tilawat short <that file>`:

    ayahs: "12:86-87"   # whole ayahs only
    template: moonlit
    reciter: ...
    phrases:   # if you like: for each ayah, the word numbers that end a screen
      86: [4, 7, 10]

 Add `--still 5` for one image,
or `--template dawn` to try another look.

`... tilawat release recordings/<name>` backs up the videos as a release of the GitHub repository that holds the recording.

The Quran text is drawn as in the Madina mushaf, 1441 edition. Add `font: hafs` to the yaml file, or `--font hafs`, for the
simpler font. The page fonts belong to the King Fahd Quran Complex and are downloaded by `setup.sh`; commercial use needs its
permission.

| Wide | Vertical | Theme | Labels |
|---|---|---|---|
| `purple_gold` | | purple and gold, domes at dusk | ruqaa |
| `kaaba` | `kaaba_night` | Makkah: the Kaaba at night, black silk with a gold belt | naskh |
| `hujurat` | `clay` | Madinah: small clay rooms, palm shade, mount Uhud | kufi |
| `voyage` | `night_sail` | a ship before dawn, a gilded frame | nastaliq |
| `mushaf` | | still and lossless, for very small files | naskh |
| | `moonlit`, `dawn` | moon over water, sunrise over dunes | ruqaa |

Wide templates with photos, for full-length videos:

| In the style of Quran television | Our own |
|---|---|
| `blue_minarets` blue night, tile medallion | `northern_lights` northern lights over snow |
| `old_stone` old domes, torn paper | `golden_dunes` dunes and blowing sand |
| `autumn_swoosh` forest behind silver curves | `andalus` arches and a rippling pool |
| `rose_domes` pink domes in a disc | `deep_sea` sunbeams under water |
| `wine_gold` velvet and gold lace | `rain` rain over misty pines |
| `teal_sky` minarets behind slanted glass | `lone_tree` the Milky Way and one tree |
| `pearls` hills by a river, strings of beads, two lines | `above_clouds` peaks over a sea of clouds |
| `meadow` green marsh and folded glass, two lines | `olive_branch` an olive branch, two lines |
| `violet_arch` storm sky, silver frame | `mashrabiya` light through a carved screen |
| `valley` a canyon under the moon | `manuscript` a cream page with a blue and gold border |

Vertical templates for shorts:

| After ideas seen online | Our own |
|---|---|
| `mushaf_page` a mushaf page, the word turns blue | `rain_glass` glowing words, rain drops on a window |
| `player` a glass card with a progress line | `north_sky` northern lights |
| `window_light` window light on a dark wall | `golden_niche` a golden arch |
| `white_bloom` a white flower on black | `waterfall` a waterfall with spray |
| `blue_deep` under a clear sea | `ink_hills` ink hills on white paper |
| `cloud_moon` the moon behind clouds | `star_river` the Milky Way |
| `violet_dusk` trees against a red sky | `zellige` blue and green tiles |
| `green_river` a green river | `sea_foam` a dark sea from above |
| `photo_card` a framed picture | `sky_opening` sunbeams through clouds |
| `blossom` pink blossom, falling petals | `lanterns` brass lanterns |

Any template works with any recording. Add `--template mushaf` to try one without changing `video.yaml`, and `--crf 10` for a
copy of a lossless video that plays on every phone. `labels: amiri` in the yaml file, or `--labels`, changes the font of the
surah, reciter and riwayah; the choices are `amiri`, `ruqaa`, `kufi` and `gulzar`.

## Riwayat

Set `riwayah` in `plan.yaml`: `hafs` (the default), `warsh` or `duri-kisai`. It changes the text, the ayah numbers, the juz
places, the font and the label. Warsh uses the King Fahd Complex's own text and font. The Complex has no text for al-Duri 'an
al-Kisa'i, so that one is the Hafs text with the differences listed by a second source applied to it. Have someone who knows the
riwayah read it before publishing.

A template (`tilawat/templates/`) draws its artwork once as layers, from code or from public-domain photos. `engine/render.cpp` keeps the layers in
memory, moves and blends them for each frame, and streams the frames to the encoder. See [ROADMAP.md](ROADMAP.md) for what is next.

A 15-minute video is about 225 MB. To change that, set `VIDEO_CRF` in `tilawat/config.py`: higher is smaller, with lower quality.

## words.json

Each word has `start` and `end` in `quran-only.mp3`, and `source_start` and `source_end` in `original.mp3`, in seconds.
`repeat` marks words the reciter went back over. `confidence` is from 0 to 1, or null for a correction made by a person.

## Limits

- `verify` can miss a leftover takbir when the last ayah itself ends in the name of Allah. Listen to the joins.
- Timings are less certain where the room echoes, and on words with low confidence.
- Tested on four long recordings by one reciter, in three riwayat, and on short parts by five others.

## Licences

The code is free software under the [GNU GPL 3.0](LICENSE). Your videos are yours. What the app downloads or includes has its own terms:

- Speech model: [rabah2026/wav2vec2-large-xlsr-53-arabic-quran-v_final](https://huggingface.co/rabah2026/wav2vec2-large-xlsr-53-arabic-quran-v_final), CC BY-NC 4.0, **non-commercial use only**. We offer a smaller copy of it, see [what was changed](docs/speech-model.md)
- Uthmani text: [quran-json](https://www.npmjs.com/package/quran-json) 3.1.2, CC BY 4.0
- Quran font: KFGQPC HAFS Uthmanic Script, King Fahd Glorious Quran Printing Complex, free to use but not to modify or sell
- Warsh text and font, and Hafs font 3.0: King Fahd Complex, from [quran-text](https://github.com/quran-ws/quran-text), CC BY 4.0
- Differences of al-Duri 'an al-Kisa'i: The-Canonical-Qurans, MIT
- The Kaaba and the Haram in the Makkah templates are drawn by code after photos on Wikimedia Commons: [Fajr prayer](https://commons.wikimedia.org/wiki/File:Kaaba%D8%A7%D9%84%D9%83%D8%B9%D8%A8%D8%A9_%D8%A7%D9%84%D9%85%D8%B4%D8%B1%D9%81%D8%A9%D8%8C%D8%B5%D9%84%D8%A7%D8%A9_%D8%A7%D9%84%D9%81%D8%AC%D8%B1.jpg) and [The Kaaba in Mecca](https://commons.wikimedia.org/wiki/File:The_Kaaba_in_Mecca,_Saudi_Arabia.jpg) by AishaAbdel (CC BY-SA 4.0), [Al Kaba](https://commons.wikimedia.org/wiki/File:Al_Kaba.jpg) by Al Badr Massa and [Makkah 2024 4](https://commons.wikimedia.org/wiki/File:Makkah_2024_4.jpg) by Justwiki (CC0). No photo is stored here.
- Photos in `tilawat/data/photos`: public domain or CC0, from [PD12M](https://huggingface.co/datasets/Spawning/PD12M). `sources.json` there lists the address of each one.
- Noise remover: [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet), MIT or Apache-2.0
- Fonts of the app: Zain and Noto Kufi Arabic, SIL Open Font License
- Label fonts: Amiri, Aref Ruqaa, Reem Kufi and Gulzar, SIL Open Font License
- Juz and hizb positions: [quran-meta](https://www.npmjs.com/package/quran-meta) 7.1.0, MIT
