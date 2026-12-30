`small-1.onnx` listens to a recitation and says which letters it hears, and when. `setup.sh` downloads it by itself.

It is made from [wav2vec2-large-xlsr-53-arabic-quran-v_final](https://huggingface.co/rabah2026/wav2vec2-large-xlsr-53-arabic-quran-v_final) by rabah2026.
Changes: most weights are in 8 bits instead of 32, and the format is ONNX. `tilawat/small.py` does this, and gives the same file every time.

Licence, the same as the original: [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Share it with credit, and not for commercial use.
The GPL of the code does not cover this file.
