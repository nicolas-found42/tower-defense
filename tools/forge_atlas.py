"""Typeset an offline route atlas using the actual graded board plates."""
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ROUTES = [
    ("Meridian", "Cover both sides of the central bend. A long beam at the turn can sweep an entire file."),
    ("Switchback", "Three long passes favour large auras. Leave room between the upper two for a survey triangle."),
    ("Narrows", "The short middle crossing is a natural choke. Slow the vanguard before the second descent."),
    ("Palisade", "A Relay near the western hairpin can reach both vertical lanes. Save the order for the climb."),
    ("Short Cut", "Budget for pursuit and range early. A battery on the southern elbow gets two chances to fire."),
    ("East Lock", "The eastern crossing sees two passes. Give a spotter Unmarked priority to cover both."),
]


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True, stdout=subprocess.DEVNULL)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        pages = []
        for i, (name, note) in enumerate(ROUTES):
            plate = ROOT / "assets" / f"board_plate{i or ''}.jpg"
            slide = work / f"plate{i}.deckcraft"
            frame = work / f"plate{i}.png"
            page = work / f"plate{i}.pdf"
            story = work / f"notes{i}.docx"
            text = work / f"notes{i}.md"
            text.write_text(f"## {i+1:02}   /   {name}\n\n{note}\n")
            run("wordcraft-cli", "convert", text, story)
            run("deckcraft-cli", "run", "--cmd", 'slide.new={"layout":"blank"}',
                "--cmd", "insert.picture=" + json.dumps({"path": str(plate), "rect": [48, 0, 864, 540]}),
                "--save", slide)
            run("deckcraft-cli", "render", slide, "--slide", "1", "--scale", "1.25", frame)
            run("designcraft-cli", "run", "--cmd", 'file.new={"width":720,"height":540,"margins":0}',
                "--cmd", "file.place=" + json.dumps({"path": str(frame), "x": 0, "y": 18, "width": 720}),
                "--cmd", "file.place=" + json.dumps({"path": str(story), "rect": [36, 434, 684, 532]}),
                "--export", page)
            pages.append(page)
        output = ROOT / "docs" / "route-atlas.pdf"
        run("pdfcraft-cli", "combine", *pages, "--out", output)
        run("pdfcraft-cli", "check", output)


if __name__ == "__main__":
    main()
