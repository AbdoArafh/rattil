# Instructions for agents

The scripts do the work. Your job is the judgement: check what `review` suggests, write `recordings/<name>/plan.yaml`, then build and verify.
"The owner" is the person whose recordings these are. Recordings are private: never commit them, or anything about them, to this repository.

## What to keep

- Keep the first Al-Fatiha, with its "Ameen", and everything recited after it in each rak'ah.
- Cut every later Al-Fatiha, with its "Ameen".
- Cut takbirs, ruku' and sujud, tashahhud, salam, qunut and other du'a, the isti'adha (unless the user wants it kept), adhan, iqama, talking and long silences.
- Keep phrases the reciter repeats.
- If anything else comes up (sujud tilawah, a mistake that is corrected, a missing part), ask the owner.

## Steps

1. Run `review`, which suggests a plan, and `analyze`, and read its table. `analysis.json` lists rough words for each phrase, with `cut_before`, the quietest
   moment before each word. A takbir often follows the last ayah closely and is inside the same phrase.
2. Work out the exact ayahs. The model's letters are rough, so check them against the Quran text: the ayahs should run in
   order without gaps. What is said before a surah belongs to that surah: `"114:basmala"`, and `"114:taawwudh"` if the
   isti'adha is kept. List the Basmala (there, or `"1:1"` in al-Fatiha) only if it is heard.
3. Correct `keep` and `cut` in `review.json` and run `plan`, or write `plan.yaml` yourself in the same layout. Always quote ayah references, because YAML
   reads `12:100` as a number. Get `original_sha256` from `analysis.json`.
   If the owner names a riwayah, set `riwayah` and use its own ayah numbers. Check it by sound at a few words where it differs.
4. Run `build`, then `verify`. Fix every error. Compare each repeat it lists with `analysis.json`.
5. Ask the owner to listen to the joins and to anything uncertain. Say which seconds to listen to.

## Videos

1. Write `recordings/<name>/video.yaml` with the `template` and the `reciter` name, spelled as the owner gave it.
2. Render a sample of about a minute with `--from` and `--to`. Pick a part with a repeat, an ayah end and, if there is one,
   a juz or hizb change. Look at frames from it, then let the owner watch it before rendering the full video.
3. Full-length wide videos have no word highlight. Short vertical videos do.
4. Check the text by eye: ayah and hizb numbers in the right digit order, marks in place, no line cut off.

- Compression is `VIDEO_CRF` in `tilawat/config.py`, now 22: about 225 MB for 15 minutes with sound. 19 is about 65% bigger
  for a very small gain. Do not go much higher than 22 for YouTube, which compresses uploads again.
- The Quran font is `madina` (Madina mushaf, 1441 edition), where each word is a drawing from its mushaf page, or `hafs`, an
  ordinary font. Choose with `font:` in the yaml file or `--font`. The words are matched to the text by letters, and an ayah
  that does not match stops the run: never work around that. Do not change the drawings, and do not add the fonts to git.
- The page fonts belong to the King Fahd Complex and are for displaying the Quran. Commercial use needs its permission.
- Line breaks prefer ayah ends and pause marks, and never leave a word such as "la" or the start of a new ayah at the end of
  a line. After changing this in `lines.py`, read all lines of a recording.
- `mushaf` is the template for very small files. It is lossless (`CRF = 0`) because nothing moves but the text. Keep it so: no
  gradients, glow, dust or slow movement, and keep the engine's `flat` operation, which turns off dithering. Text fades are
  about half of its size, so keep them short.
- The engine writes a frame again instead of drawing it when nothing changed, but only if every operation in the scene is one
  it knows to be still (see `still` in `engine/render.cpp`). One moving layer turns this off for the whole video.
- Lossless H.264 does not play on many phones. For sharing, also render with `--crf 10`, which looks the same and plays anywhere.
- Fine patterns that move in every frame cost the most. In `purple_gold` the rippling silk is about 73% of the file, while
  dust, stars and mist cost almost nothing. Measure the size of a sample when making a template.
- Layers hidden behind an opaque layer should be skipped with the engine's `rows` operation, to save time.
- Labels: every video shows the surah, the reciter and the riwayah. Each template names the font that suits it in `LABELS`. Tall
  names such as al-Hujurat and al-Fath reach far above the line: check a new template with them, and use `fit` from `text.py`.
- Never invent the look of a real place such as the Kaaba, the Haram or the Prophet's mosque. First find free photos or a free
  3D model (Wikimedia Commons for example), draw from them, compare the result side by side, and note the sources.
- For the Makkah templates, the floor around the Kaaba is marble. Never show water there, and write no text on the kiswa.
- Artwork is drawn by code or made from photos. Use only public domain or CC0 photos, and add each one to `tilawat/data/photos/sources.json`.
  Look at the whole photo first: no people or animals (paint over tiny ones), no readable writing, no logo, and nothing from another faith.
  No music or added sounds, and no other channel's logo, name or artwork; only its general style may be followed.
- Keep photos still and let clouds, water, leaves or light move over them (`drift`, `ripple`, `sway`, `shimmer`): a photo that moves as a whole
  makes the file much bigger. `picture.py` has the tools for photos, and `wide.py` the places of the text for wide templates.
- Two copies of the repository must not share one `cache/` folder, because the compiled engine is in it.

## Shorts

- **Never start or end inside an ayah.** `ayahs` takes only ayah numbers, so the tool enforces this. The same goes for text: when
  suggesting a passage to the owner, show how it really starts, including words such as "qala".
- Suggest passages with a complete meaning, ideally 20-45 seconds and at most 60. The meaning decides, not the length.
  Let the owner choose.
- Write `recordings/<name>/shorts/<surah>-<ayahs>.yaml`, then run `short` on it. It prints every screen with its word numbers.
  A short of one ayah holds one whole recitation of it, even if the reciter started it again; a short of several ayahs holds everything between them.
- Set `phrases` so that no screen breaks the meaning, such as separating "la" from its verb. Aim for 2-5 words on a screen.
  Use word numbers, never typed Quran text. A screen never mixes two ayahs.
- The templates are listed in the README. Any of them works with any passage. Change `template` in the short's file, or add `--template <name>` to try one; that writes a separate video.
- A new template is one file in `tilawat/templates/` with a `LOOK` (colours, height of the text) and a `scene`. Text, highlighting
  and labels come from `vertical.py`; do not copy them. Never put a passage, a name or a length in a template. Check it with
  two passages, on one-line and two-line screens, and make sure the gold word stands out from the white ones.
- After changing `vertical.py` or the engine, compare stills of the other templates before and after.
- Style: one phrase at a time, a dark and calm scene with much empty space, small labels, the current word in gold.
  No subscribe buttons, emoji or moving hands. Keep text clear of the right edge and the bottom fifth, where apps draw buttons.

## Rules

- Never edit audio, `words.json` or `ayahs.srt` directly. If a label is wrong, add it to `corrections` in the plan with a comment
  saying who confirmed it.
- A cut inside a rak'ah, where the room still echoes, needs `crossfade: 0.12` on the later range. Without it a pause is put in,
  which sounds like a hole. `echo: {from, to}` makes it longer with a fading echo from another place, best after a similar sound. Compare the loudness on both sides of every join with the original.
- For a knock or a bump in the sound, use `soften` in the plan: `{from, to, db}`, in seconds of the original.
- `review` suggests a plan on its own. On four recordings it came within half a second of the plans made by hand, but does not find
  a false start in the middle of an ayah. Check it like your own work: what is `sure: false`, the edges, and the repeats.
- `models/small-1.onnx` does the listening. For the large model, install `requirements-large.txt` and set `TILAWAT_SPEECH=large` for `fetch` and every step.
  Rebuilding with another model moves a few words a little. `./setup.sh --exact` installs a pinned FFmpeg, for the same bytes everywhere.
- Sound: use `sound: clean` in `video.yaml` when there is wind or noise, and let the owner hear a sample. Raise `VERSION` in `sound.py` after changing it.
- The app (`tilawat/app.py`, `tilawat/ui/`) only runs these commands. Long steps call `report` from `progress.py`, and their usual cost is in `COST`.
  Texts are in `ui/words.js` in both languages. One colour has one meaning: tile stays, grey goes, saffron needs an answer. No gradients,
  cards inside cards, emoji or shadows. After adding a template, list it in `data/templates.json` and run `previews --template <name>`.
- Keep the install small: no new package without saying its size, and use what the computer already has. The app has no window library.
- Never write Quran text yourself. It always comes from the pinned text.
- Keep recording-specific values out of the code. Settings that apply to every recording go in `tilawat/config.py`.
- After changing the code, rebuild a recording made before and check that the differences are intended.
- Do not add agent or tool credits to commits, code or documents.
