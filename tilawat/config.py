"""Everything that affects the output, in one place. Nothing here is specific to one recording."""
import os
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "models"
CACHE = ROOT / "cache"

MODEL = "rabah2026/wav2vec2-large-xlsr-53-arabic-quran-v_final"  # CC BY-NC 4.0
MODEL_REV = "4fa02a03bef450663152d49f39cb7af4544589b4"
# "small" is the same model in 8 bits: 355 MB, without PyTorch, and as good in our tests. "large" needs requirements-large.txt.
# They place a few words some hundredths of a second apart.
SPEECH = os.environ.get("TILAWAT_SPEECH", "small")
_HF = f"https://huggingface.co/{MODEL}/resolve/{MODEL_REV}/"
_GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
_CQ = "https://raw.githubusercontent.com/ShinShinningstonvonShinberg/The-Canonical-Qurans/7673ba3efc89ed4889a9a5dcd9b871a4f58326f4/JSON_and_JSONL/JSONL/Text/"
_QW = "https://raw.githubusercontent.com/quran-ws/quran-text/c35385e48f8a140ae24d1ecca375b29631d08334/data/"
FILES = {  # name: (url, sha256)
    # Made from the next one by small.py, and offered in our releases. Same licence.
    "small-1.onnx": ("https://github.com/AbdoArafh/rattil/releases/download/speech-1/small-1.onnx", "3f32f82810ac54a665c389b11a834f75a9fdb880fb7b86aa04b9af5cf2ba0db0"),
    "model.safetensors": (_HF + "model.safetensors", "bf65674a26eb4ef7042cedade96c3c8f8cbd04f3a7d1a68eadceec8ed0f99ecb"),
    "config.json": (_HF + "config.json", "56868371643cb1a350fa336b246882505c3aa87d86b31990808b426bb8175230"),
    "vocab.json": (_HF + "vocab.json", "60b9e6174798b6e1a92c92fb5935e32522aebaca4cdd1f481fd220346471644c"),
    # Plain-spelling Quran text the model was trained on: used to align.
    "quran_text.txt": (_HF + "quran_text.txt", "00e54379cb719fd0cc3ac7e3c72bd25f15b54b8eeda40cd1404f3bd52d04fd28"),
    # Uthmani Quran text (quran-json 3.1.2, CC BY 4.0): used for display.
    "quran-json.tgz": ("https://registry.npmjs.org/quran-json/-/quran-json-3.1.2.tgz", "d1454352cae9c7506d28d160486b2eb62472d45e36e01cee192d8ade889a6d49"),
    # Madina mushaf, 1441 edition: King Fahd Complex fonts with every word as drawn on its page, and a table of which is which.
    # The fonts are only for displaying the Quran; commercial use needs the Complex's permission.
    "quran-qcf4.tgz": ("https://registry.npmjs.org/quran-qcf4/-/quran-qcf4-1.1.0.tgz", "59ebe0b551f4948d4143970d88abd1dc05339a766ce76ea669455196efdd1207"),
    # King Fahd Complex general font, the "hafs" option. The Uthmani text uses its encoding, and other fonts draw some tanween marks wrongly.
    "UthmanicHafs1Ver18.ttf": ("https://raw.githubusercontent.com/quran/quran.com-frontend-next/production/public/fonts/quran/hafs/uthmanic_hafs/UthmanicHafs1Ver18.ttf", "a0636e68e375af9552470d67773936f54d536e6586ce2608311b2fe7f9cbec3a"),
    # Warsh 'an Nafi': the King Fahd Complex's own text (2026) and font, with its ayah numbers and juz places.
    "warsh.json": (_QW + "mushaf/warsh.json", "4304dfe9b74b618067ac11c19bc78fd2520c975a1e920d1c9611a5055f2bccd7"),
    "UthmanicWarsh-v-3.0.ttf": (_QW + "fonts/UthmanicWarsh-v-3.0.ttf", "b644f1c6665baa95c9c0ab40b01a7f3e89edc42a0f50d3b244318a843bec81a9"),
    # Al-Duri 'an al-Kisa'i has no King Fahd edition. These two (MIT) show where it differs from Hafs, and that is applied to the Hafs text.
    # Its font is the King Fahd Hafs font 3.0, which places the dot of imalah correctly.
    "UthmanicHafs-v-3.0.ttf": (_QW + "fonts/UthmanicHafs-v-3.0.ttf", "5c47602425fb4190327ab9e1a2e8ed2f53dceaf595d8ccc29ac32b8b209ad398"),
    "canonical-hafs.jsonl": (_CQ + "05_Asim_Hafs.jsonl", "6e99c8894c98d8dce299380700deb900f91fc99954767c8de3cb89772f072528"),
    "canonical-duri-kisai.jsonl": (_CQ + "16_Kisai_Duri.jsonl", "92e41b1f5375c2f9199b8f50b6b8c4f4346d51e78a72d5689a3dab97ffe57059"),
    # Fonts for the labels around the verse, all OFL
    "Amiri-Regular.ttf": (_GF + "amiri/Amiri-Regular.ttf", "ab391c4147d054c48976e98322ad0eefe1427aa0e0502a12a4c75d80a70cfcd7"),
    "Amiri-Bold.ttf": (_GF + "amiri/Amiri-Bold.ttf", "cfccb794268e7d573d857e6d6a67f89cf8a053e8ffd85dfa0c8ec1bb36fc4827"),
    "ReemKufi.ttf": (_GF + "reemkufi/ReemKufi%5Bwght%5D.ttf", "33ead1986cd48c138c4d906c9e5a6341877268461f97623409a2014de1cd4aa4"),
    "Gulzar-Regular.ttf": (_GF + "gulzar/Gulzar-Regular.ttf", "246337973ac64e8b70fe611405dcf32a395a8885c4497dc45dbc4975d3ac0831"),
    "ArefRuqaa-Regular.ttf": (_GF + "arefruqaa/ArefRuqaa-Regular.ttf", "ceb786d83ba92f35e96efcd8623c2858d288e0c543c8761ba35b1020989464f9"),
    "ArefRuqaa-Bold.ttf": (_GF + "arefruqaa/ArefRuqaa-Bold.ttf", "247071015b7eefd63f94d6e47949c5d10294ed31bd432f809ba9a219d93f91bb"),
}

# The same small model in parts, for as long as the release above is not there. Remove this and the repository once it is.
SMALL_PARTS = [f"https://raw.githubusercontent.com/AbdoArafh/rattil-models/main/small-1.onnx.{i}" for i in range(4)]
SMALL_SIZE = 355258381

# Noise remover (DeepFilterNet 0.5.6, MIT or Apache-2.0), one program for each system. Only the one for this computer is downloaded.
_DF = "https://github.com/Rikorose/DeepFilterNet/releases/download/v0.5.6/deep-filter-0.5.6-"
_DFS = {  # (system, processor): (name, sha256)
    ("linux", "x86_64"): ("x86_64-unknown-linux-musl", "70775e251eee44c0f2451a1e833326cf8bcbbe304d3e7cd12851e6fce72ef7da"),
    ("linux", "aarch64"): ("aarch64-unknown-linux-gnu", "14e02a1c0028f3ca0bdf83b62b3336e56ba0556894ef295a95e8573f06557166"),
    ("darwin", "arm64"): ("aarch64-apple-darwin", "4601e7f4e4c03e59a4c5b5000216ef3add3e808799cfccd95e14e83ea4611081"),
    ("darwin", "x86_64"): ("x86_64-apple-darwin", "d3be84003acb7c23e738ad7f70a158ec779a8d233a82e7fa3e717d112eb5b50f"),
}
DEEP_FILTER = {k: f"deep-filter-{n}" for k, (n, _) in _DFS.items()}
if _here := _DFS.get((sys.platform, platform.machine())):
    FILES[f"deep-filter-{_here[0]}"] = (_DF + _here[0], _here[1])

RATE = 16000          # model sample rate
HOP = 320             # samples per model frame
FRAME = HOP / RATE    # 0.02 s
QUIET_ABOVE_FLOOR = 10  # dB above the noise floor that still counts as silence
CHUNK_MIN, CHUNK_MAX = 5, 16  # seconds of audio given to the model at once
WORKERS = 4

REPEAT_PENALTY = 12.0  # log-prob cost of going back; lower finds more (and more false) repeats
REPEAT_WORDS = 14      # how many words back a repeat may start

OUT_RATE = 44100
BITRATE = "192k"
FADE_IN, FADE_OUT = 0.08, 0.20
JOIN_PAUSE, END_PAUSE = 1.2, 1.0  # seconds of the room's own background sound
LOW_CONFIDENCE = 0.1

QURAN_FONT = "madina"  # or "hafs"; video.yaml, a short's file or --font can choose another
LABEL_FONT = "amiri"  # surah, reciter, riwayah and juz, when the template does not name its own; see LABELS in text.py
VIDEO_FPS = 25
VIDEO_CRF = 22  # lower is better quality and a bigger file: 19 is about 65% bigger
