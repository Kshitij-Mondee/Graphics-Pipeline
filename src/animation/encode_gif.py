"""frames -> high-quality GIF. ffmpeg two-pass palettegen by default (great
quality, small files); gifski if installed and --gifski is passed (max quality).
Same pipeline works for Manim, matplotlib, or Remotion frame output."""
import argparse, os, shutil, subprocess, sys, tempfile

def encode(frames_dir, out_gif, fps=18, width=720, pattern="f%03d.png", gifski=False):
    os.makedirs(os.path.dirname(os.path.abspath(out_gif)), exist_ok=True)
    if gifski and shutil.which("gifski"):
        files = sorted(os.path.join(frames_dir, f) for f in os.listdir(frames_dir) if f.endswith(".png"))
        subprocess.run(["gifski", "-o", out_gif, "--fps", str(fps), "--width", str(width), *files], check=True)
        return out_gif
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not found - install it (see README) or pass --gifski with gifski installed.")
    pal = os.path.join(tempfile.gettempdir(), "gp_palette.png")
    vf = f"fps={fps},scale={width}:-1:flags=lanczos"
    src = os.path.join(frames_dir, pattern)
    subprocess.run(["ffmpeg", "-y", "-framerate", str(fps), "-i", src, "-vf", vf+",palettegen=stats_mode=full",
                    pal, "-loglevel", "error"], check=True)
    subprocess.run(["ffmpeg", "-y", "-framerate", str(fps), "-i", src, "-i", pal, "-lavfi",
                    vf+",paletteuse=dither=sierra2_4a", out_gif, "-loglevel", "error"], check=True)
    return out_gif

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frames_dir"); ap.add_argument("out_gif")
    ap.add_argument("--fps", type=int, default=18); ap.add_argument("--width", type=int, default=720)
    ap.add_argument("--gifski", action="store_true")
    a = ap.parse_args()
    out = encode(a.frames_dir, a.out_gif, a.fps, a.width, gifski=a.gifski)
    print("GIF=%s" % out)

if __name__ == "__main__":
    main()
