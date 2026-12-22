"""Rebuild both campuses and their interchangeable close-ups."""

import argparse
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import guanshanhu
import xingtan
from mesh import Glb

FRONTEND = Path(__file__).resolve().parents[1] / "frontend"
BUDGETS = json.loads(Path(__file__).with_name("budgets.json").read_text())
ASSETS = FRONTEND / "public/campus-preview"


def check(glb, path, overview=False):
    count = sum(len(mesh["primitives"]) for mesh in glb.meshes)
    triangles = sum(
        glb.accessors[primitive["indices"]]["count"] // 3
        for mesh in glb.meshes
        for primitive in mesh["primitives"]
    )
    budget = BUDGETS["overview" if overview else "detail"]
    if (
        triangles > budget["triangles"]
        or count > budget["primitives"]
        or path.stat().st_size > budget["sizeKiB"] * 1024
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
        subprocess.run(["deno", "run", "-A", FRONTEND / "scripts/compress-campus.mjs", *assets], check=True)
        for asset in assets:
            if asset.stat().st_size > BUDGETS["transferKiB"] * 1024:
                raise ValueError(f"Compressed size budget exceeded for {asset.name}")
        for asset in assets:
            asset.replace(output / asset.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ASSETS)
    build(parser.parse_args().output)
