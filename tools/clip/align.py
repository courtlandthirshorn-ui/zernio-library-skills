#!/usr/bin/env python3
"""Add word timings to a WhisperX json (made with --no_align) in place.
usage: align.py audio.mp4 transcript.json
Uses the HF model facebook/wav2vec2-large-960h-lv60-self (download.pytorch.org moved hosts)."""
import json, sys, whisperx
audio_p, tj = sys.argv[1:3]
d = json.load(open(tj))
model, meta = whisperx.load_align_model(language_code="en", device="cpu",
                                        model_name="facebook/wav2vec2-large-960h-lv60-self")
audio = whisperx.load_audio(audio_p)
out = whisperx.align(d["segments"], model, meta, audio, "cpu", return_char_alignments=False)
json.dump({"segments": out["segments"], "language": "en"}, open(tj, "w"))
print(tj, sum(len(s.get("words", [])) for s in out["segments"]), "words")
