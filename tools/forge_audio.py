#!/usr/bin/env python3
"""Composes and bounces the 10-second "Armament March" backing track using
Storytold SoundCraft (subtractive synth lead/bass/pad + drum_synth percussion),
then normalizes the WAV with SoundCraft's converter.

Outputs:
  docs/evidence/armament-march.scraft
  docs/evidence/armament-march.wav (10s, 48 kHz, 24-bit, peak normalized)
"""
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCE = os.path.join(ROOT, "docs", "evidence")
os.makedirs(EVIDENCE, exist_ok=True)


def main():
    cmds = []

    def add(cid, params):
        cmds.extend(["--cmd", f"{cid}={json.dumps(params)}"])

    add("session.new", {"name": "Armament March", "sample_rate": 48000, "bit_depth": 24, "template": "blank"})
    for name, plugin in [("Lead Synth", "subtractive_synth"), ("Bass Synth", "subtractive_synth"), ("Pad Synth", "subtractive_synth"), ("Drum Synth", "drum_synth")]:
        add("track.new", {"kind": "instrument", "name": name, "instrument": plugin, "format": "stereo"})
    # Clip IDs 5..8 correspond to tracks 1..4 (session has no prior items).
    for tr in range(1, 5):
        add("midi.new_clip", {"track": tr, "start": 0, "length": 9600})

    lead = [62, 69, 65, 62, 60, 67, 64, 60, 58, 65, 62, 58, 57, 64, 61, 57, 62, 65, 69, 74]
    for i, pitch in enumerate(lead):
        add("midi.note_add", {"clip": 5, "pitch": pitch, "start_ticks": i * 480, "length_ticks": 440, "velocity": 112})

    bass = [50, 45, 46, 41, 48, 43, 45, 40, 50, 50]
    for i, pitch in enumerate(bass):
        add("midi.note_add", {"clip": 6, "pitch": pitch, "start_ticks": i * 960, "length_ticks": 900, "velocity": 115})

    chords = [[50, 53, 57, 62], [46, 50, 53, 58], [48, 52, 55, 60], [45, 48, 52, 57]]
    for ci, chord in enumerate(chords):
        for pitch in chord:
            add("midi.note_add", {"clip": 7, "pitch": pitch, "start_ticks": ci * 2400, "length_ticks": 2300, "velocity": 80})

    for i in range(10):
        add("midi.note_add", {"clip": 8, "pitch": 36, "start_ticks": i * 960, "length_ticks": 240, "velocity": 120})
        add("midi.note_add", {"clip": 8, "pitch": 38, "start_ticks": i * 960 + 480, "length_ticks": 240, "velocity": 105})
    for i in range(20):
        add("midi.note_add", {"clip": 8, "pitch": 42, "start_ticks": i * 480, "length_ticks": 120, "velocity": 72})

    scraft = os.path.join(EVIDENCE, "armament-march.scraft")
    raw_wav = os.path.join(EVIDENCE, "armament-march.raw.wav")
    final_wav = os.path.join(EVIDENCE, "armament-march.wav")
    subprocess.run(
        ["soundcraft-cli", "run", "--save", scraft, "--bounce", raw_wav, "--start", "0", "--end", "10"] + cmds,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    subprocess.run(["soundcraft-cli", "convert", raw_wav, final_wav, "--normalize", "--bit-depth", "24"], check=True, stdout=subprocess.DEVNULL)
    os.unlink(raw_wav)
    print("wrote", scraft, "and", final_wav)


if __name__ == "__main__":
    main()
