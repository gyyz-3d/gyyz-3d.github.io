"""Guanshanhu campus geometry and overview layers."""

from mesh import Mesh

from . import architecture, arts, east, international, landscape, sports, west
from .boya import boya
from .clinic import clinic
from .dining import dining
from .lakeside import north_block
from .residences import residences
from .solids import SolidMesh

ZONES = (
    "hill",
    "garden",
    "north",
    "residences",
    "services",
    "boya",
    "sport",
    "east-sport",
    "plaza",
    "courts",
)


def region(zone, detail):
    m = SolidMesh() if detail and zone not in ("east-sport", "plaza") else Mesh()
    if zone == "north":
        north_block(m, detail)
        landscape.lake(m, detail)
    if zone == "residences":
        residences(m, detail)
    if zone == "services":
        landscape.north_approach(m, detail)
        clinic(m, detail)
        dining(m, detail)
    if zone == "boya":
        boya(m, detail)
    if zone == "hill":
        landscape.forest_path(m, detail)
        west.build(m, detail)
        arts.foothills(m, detail)
    if zone == "garden":
        west.academy(m, detail)
    if zone in ("plaza", "courts"):
        architecture.build(m, zone, detail)
    if zone == "courts":
        international.build(m, zone, detail)
    if zone == "sport":
        sports.build(m, detail)
    if zone == "east-sport":
        sports.east_grounds(m, detail)
        east.build(m, detail)
    if isinstance(m, SolidMesh):
        m.prune()
    if not m.triangles:
        raise ValueError(f"Missing geometry for {zone}")
    return m


def ground():
    ground = Mesh()
    for part in (
        landscape.slab,
        landscape.roads,
        landscape.planting,
        landscape.mountain,
    ):
        part(ground)
    return ground
