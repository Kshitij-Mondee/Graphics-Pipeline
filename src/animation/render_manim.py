"""Install-aware wrapper around the Manim CLI. Renders the requested scene if
Manim is present; otherwise prints exactly what to install (Manim cannot run
inside Cowork). Supports the GPU (OpenGL) renderer via --opengl."""
import argparse, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_FILE = os.path.join(HERE, "scenes_manim.py")

GUIDE = """
Manim is not installed in this environment (expected inside Cowork).
Run on YOUR machine:

  1) winget install Gyan.FFmpeg          # ffmpeg on PATH
  2) pip install manim
  3) CPU (default, most reproducible):
       manim -pql {file} {scene}
     GPU (OpenGL, often faster for heavy/3D/preview):
       manim -pql --renderer=opengl --write_to_movie {file} {scene}
""".strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scene", nargs="?", default="NormalAreaScene")
    ap.add_argument("--file", default=DEFAULT_FILE, help="scenes_manim.py or scenes_concepts.py")
    ap.add_argument("-q", "--quality", default="h", choices=list("lmph"))
    ap.add_argument("--gif", action="store_true")
    ap.add_argument("--opengl", action="store_true", help="GPU renderer (needs working OpenGL drivers)")
    a = ap.parse_args()
    if not shutil.which("manim"):
        print(GUIDE.format(file=os.path.relpath(a.file), scene=a.scene)); sys.exit(3)
    cmd = ["manim", f"-q{a.quality}"]
    if a.gif:
        cmd.append("--format=gif")
    if a.opengl:
        # GPU path: OpenGL needs --write_to_movie to write a file (else it opens a
        # live window); projection shaders improve GPU utilisation.
        cmd += ["--renderer=opengl", "--write_to_movie",
                "--use_projection_stroke_shaders", "--use_projection_fill_shaders"]
    cmd += [a.file, a.scene]
    print("[manim] " + " ".join(cmd))
    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    main()
