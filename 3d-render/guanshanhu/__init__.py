"""Guanshanhu campus geometry and overview layers."""

from mesh import Mesh

from . import architecture, arts, east, international, landscape, sports, west
from .solids import SolidMesh

ZONES = ("hill", "garden", "north", "sport", "east-sport", "plaza", "courts")


def region(zone, detail):
    m = SolidMesh() if detail and zone in ("courts", "hill", "garden", "north", "sport") else Mesh()
    if zone == "north":
        landscape.north(m, detail)
        landscape.lake(m, detail)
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
