# Roadmap

Now: beta, Linux only.

- [x] Automatic cutting with a review
- [x] A small speech model, without PyTorch
- [x] Sound without wind, in two strengths, with the original as an option
- [x] 50 templates, all of them for any recording
- [x] Hafs, Warsh, al-Duri 'an al-Kisa'i
- [x] The app, installed from a clone with `setup.sh` on Linux
- [ ] Find false starts in the middle of an ayah, and let the user cut any place by hand
- [ ] Templates as files
- [ ] Logo
- [ ] Installers
- [ ] Windows
- [ ] macOS: some code is there, but it was never tried. `setup.sh` stops there unless `RATTIL_TRY_MAC=1` is set
- [ ] A review of the al-Duri 'an al-Kisa'i text by someone qualified. It is experimental until then
- [ ] More riwayat
- [ ] `translation`: a published translation under the verse, with its source credited. Off by default
- [ ] `tafsir`: a short text from a published tafsir such as Al-Muyassar, copied exactly and credited, never written by an agent. Off by default
- [ ] An optional logo of the reciter or mosque in the videos

## Plan

For imams and reciters who are not technical. Free forever. Arabic first, then English. Every riwayah the tool knows is supported;
Hafs is the default, and the user chooses another one.

- **One list of decisions.** The tool does what it is sure of and writes the rest as questions with a sound to play and a suggested
  answer: a second Fatiha, a repeat or a mistake, a join, the sound cleaning, the template, the shorts. The app shows the list, and an
  agent answers the same list with commands. No AI account is needed for the app.
- **Stack.** Python for the tool, the C++ engine as a ready-made program, ONNX Runtime instead of PyTorch, FFmpeg, and a web interface
  (plain JavaScript, nothing to build) in a window of the browser or WebKit that the computer already has. PyInstaller and GitHub Actions make the installers.
- **Two installers.** Slim: small, and downloads the model, fonts and texts the first time it runs. Full: everything inside, works with no
  internet at all. Both take the files from our own GitHub release, with the original address as a second choice, and check each file's
  sha256. Files whose terms do not allow copying stay at their original address and out of the full installer.
- **Templates come and go as files.** The user can import a template from anywhere, export any template to share it, and get new ones from
  our GitHub with one button.
  - A template becomes one file, `name.rattil`: a zip with a description of the scene (layers, movements, places and colours of the text),
    its pictures and a still. It is data, never code, so a file from a stranger can draw but cannot run anything. The present templates are
    Python, so they must first be exported to this form; a template made by an agent or a designer is written in it directly.
  - Import: a button, or dropping the file on the window. The app checks the file (known operations only, limits on size and number of
    pictures, no paths outside it, a version number), shows a still, and only then adds it. A damaged or newer file gets a clear message.
  - Export: one button on any template, also one the user changed. It keeps the name, maker, licence and sources of the pictures.
  - Update: the app compares its list with the one in our GitHub release, says how many are new or changed, and one button downloads them
    all. Each file's sha256 is checked. A template the user changed is kept, and the new one is put beside it. Without internet nothing breaks.
  - A finished video notes the template's version, so an update never changes a video that is made again.
- **Logo** for رتّل: an app icon that is clear at 16 pixels, a version with the name, and light and dark forms. No Quran text in it.
  Several sketches first, then the owner chooses.

To settle before a full installer: whether the terms of the King Fahd Complex fonts and texts allow copying them. Until then they are downloaded
from their present address.
