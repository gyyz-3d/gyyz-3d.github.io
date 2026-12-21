"""Rebuild both campuses and their interchangeable close-ups."""

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import guanshanhu
import xingtan
from mesh import Glb

FRONTEND = Path(__file__).resolve().parents[1] / "frontend"
ASSETS = FRONTEND / "public/campus-preview"


def check(glb, path, overview=False):
    count = sum(len(mesh["primitives"]) for mesh in glb.meshes)
    triangles = sum(
        glb.accessors[primitive["indices"]]["count"] // 3
        for mesh in glb.meshes
        for primitive in mesh["primitives"]
    )
    # Keep the original geometry and decoded size limits even after compression.
    limit = (2048 - 160 if overview else 1536) * 1024
    if (
        triangles > (80_000 if overview else 60_000)
        or count > (40 if overview else 24)
        or path.stat().st_size > limit
    ):
        raise ValueError(f"Budget exceeded for {path.name}")
    print(f"  {triangles} triangles, {count} primitives")


def write_campus(folder, prefix, ground, zones, draw, camera):
    def model():
        glb = Glb()
        if prefix == "xingtan":
            glb.model["asset"]["generator"] = "Xingtan Lane campus miniature"
        return glb

    campus = model()
    campus.add("base", ground)
    for zone in zones:
        campus.add("zone_" + zone, draw(zone, False))
        close = model()
        close.add("detail_" + zone, draw(zone, True))
        path = folder / f"{prefix}-{zone}.glb"
        close.write(path)
        check(close, path)
    campus.hero(**camera)
    path = folder / f"{prefix}-yizhong.glb"
    campus.write(path)
    check(campus, path, overview=True)


def build(output):
    output.mkdir(parents=True, exist_ok=True)
    # Finish all budgets before replacing any previously published model.
    with TemporaryDirectory(dir=output) as tmp:
        write_campus(Path(tmp), "guiyang", guanshanhu.ground(), guanshanhu.ZONES, guanshanhu.region, {})
        write_campus(Path(tmp), "xingtan", xingtan.ground(), xingtan.ZONES, xingtan.region, xingtan.HERO)
        assets = sorted(Path(tmp).glob("*.glb"))
        subprocess.run(["bun", FRONTEND / "scripts/compress-campus.mjs", *assets], check=True)
        for asset in assets:
            if asset.stat().st_size > 640 * 1024:
                raise ValueError(f"Compressed size budget exceeded for {asset.name}")
        for asset in assets:
            asset.replace(output / asset.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ASSETS)
    build(parser.parse_args().output)
