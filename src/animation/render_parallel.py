"""Scene-level parallel Manim rendering: each scene runs in its own `manim`
subprocess, N at a time (--jobs). This is the reliable way to use all your cores,
because Manim does NOT parallelize the frames of a single scene."""
import argparse, ast, concurrent.futures, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_FILES = [os.path.join(HERE, "scenes_manim.py"), os.path.join(HERE, "scenes_concepts.py"),
                 os.path.join(HERE, "scenes_showcase.py")]

def scene_classes(path):
    """Discover Scene subclasses via AST (no need to import manim)."""
    if not os.path.exists(path):
        return []
    out = []
    for node in ast.parse(open(path).read()).body:
        if isinstance(node, ast.ClassDef):
            for b in node.bases:
                nm = b.id if isinstance(b, ast.Name) else (b.attr if isinstance(b, ast.Attribute) else "")
                if nm.endswith("Scene"):
                    out.append(node.name); break
    return out

def discover(files):
    return [(f, c) for f in files for c in scene_classes(f)]

def render_one(file, scene, quality, opengl, gif):
    cmd = ["manim", f"-q{quality}"]
    if gif:
        cmd.append("--format=gif")
    if opengl:
        cmd += ["--renderer=opengl", "--write_to_movie",
                "--use_projection_stroke_shaders", "--use_projection_fill_shaders"]
    cmd += [file, scene]
    t = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True)
    return (scene, os.path.basename(file), round(time.time()-t, 1), p.returncode,
            (p.stderr or "")[-400:] if p.returncode else "")

def main():
    ap = argparse.ArgumentParser(description="Render many Manim scenes in parallel")
    ap.add_argument("scenes", nargs="*", help="scene names (default: all discovered)")
    ap.add_argument("--jobs", type=int, default=0, help="parallel scenes at once (0 = all cores)")
    ap.add_argument("--quality", default="l", choices=list("lmph"))
    ap.add_argument("--opengl", action="store_true")
    ap.add_argument("--gif", action="store_true")
    ap.add_argument("--files", nargs="*", default=DEFAULT_FILES)
    ap.add_argument("--list", action="store_true", help="just list discovered scenes")
    a = ap.parse_args()

    targets = discover(a.files)
    if a.list:
        for f, s in targets:
            print(f"{s}\t{os.path.relpath(f)}")
        return
    if not shutil.which("manim"):
        print("Manim not installed (expected inside Cowork). On your machine: pip install manim, then re-run.")
        sys.exit(3)
    if a.scenes:
        want = set(a.scenes); targets = [t for t in targets if t[1] in want]
    if not targets:
        print("No matching scenes found."); sys.exit(1)
    jobs = a.jobs if a.jobs > 0 else (os.cpu_count() or 1)
    print(f"Rendering {len(targets)} scene(s) across {jobs} worker(s)...")
    t0 = time.time(); results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as ex:
        futs = [ex.submit(render_one, f, s, a.quality, a.opengl, a.gif) for f, s in targets]
        for fut in concurrent.futures.as_completed(futs):
            r = fut.result(); results.append(r)
            print(f"  [{'OK ' if r[3]==0 else 'FAIL'}] {r[0]:<24} {r[2]:>6}s")
            if r[3] != 0 and r[4]:
                print("        " + r[4].replace("\n", " ")[:300])
    wall = round(time.time()-t0, 1); ssum = round(sum(r[2] for r in results), 1)
    fails = sum(1 for r in results if r[3] != 0)
    print(f"\nDone: {len(results)-fails}/{len(results)} ok | wall {wall}s | "
          f"serial would be ~{ssum}s | saved ~{round(ssum-wall,1)}s")
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
