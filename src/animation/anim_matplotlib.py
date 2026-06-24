"""Lightweight concept animations -> PNG frame sequences. Runs anywhere (no Manim).
Frames are INDEPENDENT and deterministic-by-index, so they can be rendered across
a process pool (--jobs) and the output is byte-identical to a serial render.
Concepts: 'clt' (Central Limit Theorem), 'pvalue' (tail-area sweep)."""
import argparse, math, os, sys
from concurrent.futures import ProcessPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from common import theme as T
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt


def _style(P):
    plt.rcParams.update({
        "figure.facecolor": P["bg"], "axes.facecolor": P["bg"], "savefig.facecolor": P["bg"],
        "text.color": P["ink"], "axes.labelcolor": P["muted"], "xtick.color": P["muted"],
        "ytick.color": P["muted"], "axes.edgecolor": P["line"], "font.size": 12, "font.family": "DejaVu Sans"})


def _build(concept):
    """Deterministic per-concept data + frame count (no RNG that depends on order)."""
    if concept == "clt":
        rng = np.random.default_rng(7)
        pop = np.clip(np.concatenate([rng.normal(3, .7, 60000), rng.normal(7.2, .9, 40000)]), 0, 10)
        N, TOTAL = 30, 900
        means = np.array([rng.choice(pop, N, replace=False).mean() for _ in range(TOTAL)])
        mu, se = pop.mean(), pop.std()/math.sqrt(N)
        counts = np.unique(np.clip(np.round(np.linspace(1, TOTAL, 64)).astype(int), 1, TOTAL))
        ks = [int(c) for c in counts] + [TOTAL]*6
        xs = np.linspace(mu-4*se, mu+4*se, 200)
        npdf = np.exp(-0.5*((xs-mu)/se)**2)/(se*math.sqrt(2*math.pi))
        return {"pop": pop, "N": N, "means": means, "mu": mu, "se": se, "xs": xs, "npdf": npdf, "ks": ks, "n": len(ks)}
    if concept == "pvalue":
        xs = np.linspace(-3.8, 3.8, 300); pdf = np.exp(-xs*xs/2)/math.sqrt(2*math.pi)
        zs = np.concatenate([np.linspace(3.0, 1.2, 54), np.full(8, 1.2)])
        return {"xs": xs, "pdf": pdf, "zs": zs, "n": len(zs)}
    raise ValueError(concept)


def _frame_clt(i, d, P, FR):
    k = d["ks"][i]; pop, N, means, mu, se = d["pop"], d["N"], d["means"], d["mu"], d["se"]
    fig, (ap, am) = plt.subplots(2, 1, figsize=(7.6, 5.4), dpi=100, gridspec_kw={"height_ratios": [1, 1.35]})
    fig.subplots_adjust(left=.10, right=.96, top=.78, bottom=.09, hspace=.66)
    fig.suptitle("Central Limit Theorem", x=.10, ha="left", y=.975, fontsize=20, fontweight="bold", color=P["ink"])
    fig.text(.10, .905, "means of random samples converge to a Normal curve", ha="left", fontsize=12, color=P["muted"])
    ap.hist(pop, bins=60, color=P["accent"], alpha=.30, density=True)
    s = np.random.default_rng(1000+i).choice(pop, N, replace=False)   # deterministic per-frame sample
    ap.plot(s, np.full_like(s, .006), "o", color=P["accent2"], ms=5, alpha=.9)
    ap.set_title("population  (n = %d drawn each time)" % N, loc="left", fontsize=11, color=P["muted"], pad=4)
    ap.set_yticks([]); ap.set_xlim(0, 10)
    for sp in ("top", "right", "left"): ap.spines[sp].set_visible(False)
    am.hist(means[:k], bins=np.linspace(mu-4*se, mu+4*se, 40), color=P["accent"], alpha=.75, density=True, edgecolor=P["bg"], linewidth=.5)
    if k > 20: am.plot(d["xs"], d["npdf"]*min(1.0, k/250), color=P["accent2"], lw=3)
    am.axvline(mu, color=P["muted"], ls="--", lw=1)
    am.set_title("distribution of the sample mean", loc="left", fontsize=11, color=P["muted"], pad=4)
    am.set_yticks([]); am.set_xlim(mu-4*se, mu+4*se)
    for sp in ("top", "right", "left"): am.spines[sp].set_visible(False)
    am.text(.98, .92, "%d samples" % k, transform=am.transAxes, ha="right", va="top", fontsize=13,
            fontweight="bold", color=P["accent2"], bbox=dict(boxstyle="round,pad=0.4", fc=P["surface"], ec=P["line"]))
    fig.savefig(os.path.join(FR, "f%03d.png" % i)); plt.close(fig)


def _frame_pvalue(i, d, P, FR):
    xs, pdf, z = d["xs"], d["pdf"], d["zs"][i]
    fig, ax = plt.subplots(figsize=(7.6, 4.3), dpi=100)
    fig.subplots_adjust(left=.06, right=.96, top=.80, bottom=.14)
    fig.suptitle("p-value = area in the tail", x=.06, ha="left", y=.95, fontsize=20, fontweight="bold", color=P["ink"])
    ax.plot(xs, pdf, color=P["accent"], lw=3.5)
    m = xs >= z; ax.fill_between(xs[m], pdf[m], color=P["accent2"], alpha=.55)
    ax.axvline(z, color=P["accent2"], ls="--", lw=2)
    area = 0.5*(1-math.erf(z/math.sqrt(2)))
    ax.text(.97, .82, "P(Z > %.2f) = %.3f" % (z, area), transform=ax.transAxes, ha="right", fontsize=15, fontweight="bold", color=P["accent2"])
    ax.set_yticks([]); ax.set_xlim(-3.8, 3.8); ax.set_ylim(0, .45)
    for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(P["muted"])
    fig.savefig(os.path.join(FR, "f%03d.png" % i)); plt.close(fig)


_FRAME = {"clt": _frame_clt, "pvalue": _frame_pvalue}


def render_chunk(concept, indices, FR, palette_name):
    """Top-level (picklable) worker: render a subset of frame indices."""
    P = T.palette(T.load(), palette_name); _style(P); d = _build(concept); fn = _FRAME[concept]
    for i in indices:
        fn(i, d, P, FR)
    return len(indices)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--concept", default="clt", choices=list(_FRAME))
    ap.add_argument("--frames-dir", default=None)
    ap.add_argument("--jobs", type=int, default=1, help="parallel worker processes (0 = all cores)")
    ap.add_argument("--palette", default=None)
    a = ap.parse_args()
    theme = T.load(); palette_name = a.palette or theme.get("active", "dark")
    n = _build(a.concept)["n"]
    FR = a.frames_dir or os.path.join(ROOT, "..", "outputs", "animation", a.concept, "frames")
    os.makedirs(FR, exist_ok=True)
    for f in os.listdir(FR):
        if f.endswith(".png"):
            os.remove(os.path.join(FR, f))
    jobs = a.jobs if a.jobs and a.jobs > 0 else (os.cpu_count() or 1)
    idx = list(range(n))
    if jobs <= 1:
        render_chunk(a.concept, idx, FR, palette_name)
    else:
        chunks = [idx[w::jobs] for w in range(jobs)]                  # round-robin = balanced load
        with ProcessPoolExecutor(max_workers=jobs) as ex:
            futs = [ex.submit(render_chunk, a.concept, ch, FR, palette_name) for ch in chunks if ch]
            for fut in futs:
                fut.result()
    print("FRAMES=%d" % n); print("FRAMES_DIR=%s" % FR); print("JOBS=%d" % jobs)


if __name__ == "__main__":
    main()
