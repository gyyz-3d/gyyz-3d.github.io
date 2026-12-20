"""Rebuild the campus and all four interchangeable close-ups."""

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import architecture
import arts
import international
import landscape
import sports
import west
from mesh import Glb, Mesh

FRONTEND = Path(__file__).resolve().parents[1] / "frontend"
ASSETS = FRONTEND / "public/campus-preview"


def region(zone, detail):
    m = Mesh()
    if zone == "hill":
        landscape.north(m, detail)
        landscape.lake(m, detail)
        west.build(m, detail)
        arts.foothills(m, detail)
    if zone in ("plaza", "courts"):
        architecture.build(m, zone, detail)
    if zone == "courts":
        international.build(m, zone, detail)
    if zone == "sport":
        sports.build(m, detail)
    if not m.triangles:
        raise ValueError(f"Missing geometry for {zone}")
    return m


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


def build(output):
    output.mkdir(parents=True, exist_ok=True)
    campus = Glb()
    ground = Mesh()
    for part in (
        landscape.slab,
        landscape.roads,
        landscape.planting,
        landscape.mountain,
    ):
        part(ground)
    campus.add("base", ground)

    # Finish all budgets before replacing any previously published model.
    with TemporaryDirectory(dir=output) as tmp:
        for zone in ("hill", "sport", "plaza", "courts"):
            campus.add("zone_" + zone, region(zone, False))
            close = Glb()
            close.add("detail_" + zone, region(zone, True))
            path = Path(tmp) / f"guiyang-{zone}.glb"
            close.write(path)
            check(close, path)
        campus.hero()
        path = Path(tmp) / "guiyang-yizhong.glb"
        campus.write(path)
        check(campus, path, overview=True)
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
