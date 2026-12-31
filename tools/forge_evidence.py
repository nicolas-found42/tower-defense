#!/usr/bin/env python3
"""Captures fresh Blood headless demo/video evidence, grades stills with
Storytold LightCraft, and muxes the gameplay video + SoundCraft march with
Storytold FilmCraft.

Outputs in docs/evidence/:
  after-open.jpg, after-combat.jpg, after-inspector.jpg,
  after-boss.jpg, after-win.jpg, after-folio.jpg   (LightCraft-developed stills)
  after-gameplay.mp4, after-campaign.mp4            (FilmCraft H.264 + AAC)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCE = os.path.join(ROOT, "docs", "evidence")
os.makedirs(EVIDENCE, exist_ok=True)


def run(args, **kw):
    r = subprocess.run(args, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise SystemExit(f"failed: {' '.join(args)}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    return r.stdout


def main():
    tmp = tempfile.mkdtemp(prefix="sb-evidence-")
    try:
        binary = os.path.join(tmp, "shape-bastion")
        shots = os.path.join(tmp, "shots")
        frames = os.path.join(tmp, "frames")
        print("  building Blood binary...")
        run(["blood", "build", "tower_defense.main", "-o", binary], cwd=ROOT)
        print("  rendering headless demo stills...")
        run([binary, "--headless-demo", shots], cwd=ROOT)
        print("  rendering 300 headless video frames...")
        run([binary, "--headless-video", frames], cwd=ROOT)

        # LightCraft develop pass on the eleven Retina screenshots.
        shot_map = [
            ("01-opening-hover.png", "after-open.jpg"),
            ("02-combat-action.png", "after-combat.jpg"),
            ("03-inspector-upgrade.png", "after-inspector.jpg"),
            ("04-boss-wave.png", "after-boss.jpg"),
            ("05-victory.png", "after-win.jpg"),
            ("06-folio-cataclysm.png", "after-folio.jpg"),
            ("07-chart.png", "after-chart.jpg"),
            ("08-relay.png", "after-relay.jpg"),
            ("09-masterwork.png", "after-masterwork.jpg"),
            ("10-draft.png", "after-draft.jpg"),
            ("11-intel.png", "after-intel.jpg"),
        ]
        for src_name, dst_name in shot_map:
            src = os.path.join(shots, src_name)
            dst = os.path.join(EVIDENCE, dst_name)
            values = 'values={"light.exposure":0.04,"light.contrast":8,"light.highlights":-8,"light.shadows":5,"color.vibrance":6}'
            run([
                "lightcraft-cli", "run", "--import", src,
                "develop.set", values,
                "app.export", f"path={dst}", "format=jpeg", "longEdge=2000", "quality=90", "conflict=overwrite",
            ], cwd=ROOT)

        # FilmCraft assembly: 300-frame sequence + normalized SoundCraft march.
        first_frame = os.path.join(frames, "frame_0000.png")
        audio = os.path.join(tmp, "march-16.wav")
        run(["loopcraft-cli", "convert", os.path.join(EVIDENCE, "armament-march.wav"), audio, "--bits", "16"])
        script = os.path.join(tmp, "film.jsonl")
        out_mp4 = os.path.join(EVIDENCE, "after-gameplay.mp4")
        lines = [
            {"id": "file.newProject", "params": {"name": "Shape Bastion — Armament Showcase"}},
            {"id": "file.importImageSequence", "params": {"path": first_frame}},
            {"id": "file.import", "params": {"paths": [audio]}},
            {"id": "file.newSequenceFromClip", "params": {"items": [1]}},
            {"id": "timeline.place", "params": {"item": 2, "track": "A1", "time": {"seconds": 0}}},
            {"id": "file.exportMedia", "params": {"path": out_mp4, "preset": "Match Source – Adaptive High Bitrate"}},
        ]
        for mode in ("gameplay", "campaign"):
            if mode == "campaign":
                run([binary, "--headless-campaign", frames], cwd=ROOT)
            lines[-1]["params"]["path"] = os.path.join(EVIDENCE, f"after-{mode}.mp4")
            with open(script, "w", encoding="utf-8") as f:
                for line in lines:
                    f.write(json.dumps(line) + "\n")
            print(f"  assembling {mode} video with FilmCraft...")
            run(["filmcraft-cli", "run", script], cwd=ROOT)
        print("  evidence stills + video written to", EVIDENCE)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
