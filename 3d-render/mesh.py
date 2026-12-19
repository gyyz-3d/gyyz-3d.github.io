"""Tiny indexed mesh writer for the Guanshanhu cutaway. Python 3.10+."""

import json
import struct
from functools import cache
from math import cos, radians, sin, tau
from random import Random


@cache
def linear(color):
    def channel(n):
        s = n / 255
        return round(255 * (s / 12.92 if s < 0.04045 else ((s + 0.055) / 1.055) ** 2.4))

    return tuple(map(channel, bytes.fromhex(color.lstrip("#"))))


def ring(x, y, z, r, n, angle=0):
    return [(x + r * cos(a), y, z + r * sin(a)) for i in range(n) for a in [angle + i * tau / n]]


class Mesh:
    def __init__(self):
        self.triangles = []

    def tri(self, a, b, c, color):
        self.triangles.append((a, b, c, color))

    def quad(self, a, b, c, d, color):
        self.tri(a, b, c, color)
        self.tri(a, c, d, color)

    def box(self, x, y, z, w, h, d, color, yaw=0):
        u, v = cos(yaw), sin(yaw)
        corners = [
            (x + i * u - j * v, z + i * v + j * u)
            for i, j in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))
        ]
        bottom, top = [[(a, b, c) for a, c in corners] for b in (y - h / 2, y + h / 2)]
        self.quad(*bottom, color)
        self.quad(*reversed(top), color)
        self.band(bottom, top, color)

    def band(self, bottom, top, color):
        for i in range(len(bottom)):
            self.quad(bottom[i - 1], top[i - 1], top[i], bottom[i], color)

    def cyl(self, x, y, z, r, h, color, n=12):
        lo, hi = (ring(x, b, z, r, n) for b in (y - h / 2, y + h / 2))
        self.band(lo, hi, color)
        for i in range(2, n):
            self.tri(lo[0], lo[i - 1], lo[i], color)
            self.tri(hi[0], hi[i], hi[i - 1], color)

    def crown(self, x, y, z, r, h, color, n=5, angle=0):
        # Staggered tilted pentagons keep canopies legible even at poster size.
        lower = ring(x, y - h * 0.28, z, r * 0.85, n, angle)
        upper = ring(x + 0.11 * r, y + h * 0.145, z - 0.1 * r, r, n, angle + 2.7 / n)
        for i in range(n):
            self.tri(lower[i - 1], upper[i - 1], lower[i], color)
            self.tri(lower[i], upper[i - 1], upper[i], color)
            self.tri(lower[i - 1], lower[i], (x, y - h * 0.5, z), color)
            self.tri(upper[i], upper[i - 1], (x - r * 0.16, y + h * 0.5, z), color)

    def tree(self, x, z, h=7, y=0, detail=False):
        rng = Random(f"{x:.3f},{z:.3f}")
        a = rng.random() * tau
        r = h * rng.uniform(0.28, 0.39)
        c = rng.choice(
            (
                "#63975a",
                "#79a562",
                "#529073",
                "#55845c",
                "#92b65f",
                "#447f65",
                "#418367",
                "#b0bc54",
                "#d39e49",
                "#dfa548",
            )
        )
        shadow = ring(x + r * 0.27, y + 0.02, z - r * 0.22, r * 0.89, 7 if detail else 4, a)
        for i in range(2, len(shadow)):
            self.tri(shadow[0], shadow[i], shadow[i - 1], "#688751")
        self.crown(x, y + 0.65 * h, z, r, 0.7 * h, c, 7 if detail else 4, a)
        if not detail:
            for dx, dz in ((0.027 * h, 0), (0, 0.027 * h)):
                self.tri((x - dx, y, z - dz), (x, y + h * 0.55, z), (x + dx, y, z + dz), "#775942")
            return
        self.cyl(x, y + 0.19 * h, z, 0.023 * h, 0.38 * h, "#6e5340", 5)
        self.cyl(x, y + 0.075 * h, z, 0.024 * h, 0.15 * h, "#efe9d7", 5)
        for i in range(3):
            a += tau / 3
            self.crown(
                x + r * 0.67 * cos(a),
                y + h * rng.uniform(0.52, 0.76),
                z + r * 0.67 * sin(a),
                0.56 * r,
                0.38 * h,
                c,
                5,
                a,
            )


class Glb:
    def __init__(self):
        self.data = bytearray()
        self.nodes, self.meshes, self.views, self.accessors = [], [], [], []
        self.model = {
            "asset": {"version": "2.0", "generator": "Guanshanhu campus miniature"},
            "extensionsUsed": ["KHR_mesh_quantization"],
            "extensionsRequired": ["KHR_mesh_quantization"],
            "nodes": self.nodes,
            "meshes": self.meshes,
            "bufferViews": self.views,
            "accessors": self.accessors,
            "materials": [
                {
                    "doubleSided": True,
                    "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 0.88},
                }
            ],
        }

    def accessor(self, data, count, kind, component, stride=None, **props):
        view = {"buffer": 0, "byteOffset": len(self.data), "byteLength": len(data)}
        if stride:
            view.update(byteStride=stride, target=34962)
        elif component == 5123:
            view.update(target=34963)
        self.data.extend(data)
        self.data.extend(bytes(-len(self.data) % 4))
        self.views.append(view)
        self.accessors.append(
            dict(bufferView=len(self.views) - 1, count=count, type=kind, componentType=component, **props)
        )
        return len(self.accessors) - 1

    def primitive(self, vertices, indices):
        # Padded triplets allow 4-byte aligned vertex fetches on WebGPU. Normals
        # are flat by definition in glTF when omitted, allowing edge sharing.
        size = len(vertices)
        p = self.accessor(
            b"".join(struct.pack("<hhhxx", *v[:3]) for v in vertices),
            size,
            "VEC3",
            5122,
            8,
            normalized=True,
            min=[min(v[i] for v in vertices) for i in range(3)],
            max=[max(v[i] for v in vertices) for i in range(3)],
        )
        c = self.accessor(
            b"".join(bytes((*v[3:], 255)) for v in vertices), size, "VEC3", 5121, 4, normalized=True
        )
        idx = self.accessor(struct.pack(f"<{len(indices)}H", *indices), len(indices), "SCALAR", 5123)
        return {"attributes": {"POSITION": p, "COLOR_0": c}, "material": 0, "indices": idx}

    def add(self, name, mesh):
        if not mesh.triangles:
            return
        axes = [[v[i] for t in mesh.triangles for v in t[:3]] for i in range(3)]
        origin = [(max(a) + min(a)) / 2 for a in axes]
        scale = [max(0.1, (max(a) - min(a)) / 2) for a in axes]
        factors = [32767 / s for s in scale]
        primitives, vertices, indices = [], {}, []
        for a, b, c, color in mesh.triangles:
            if len(vertices) > 65532:
                primitives.append(self.primitive(vertices, indices))
                vertices, indices = {}, []
            rgb = linear(color)
            for v in (a, b, c):
                xyz = tuple(round((v[i] - origin[i]) * factors[i]) for i in range(3))
                key = (*xyz, *rgb)
                indices.append(vertices.setdefault(key, len(vertices)))
        primitives.append(self.primitive(vertices, indices))
        self.nodes.append({"name": name, "mesh": len(self.meshes), "translation": origin, "scale": scale})
        self.meshes.append({"name": name, "primitives": primitives})
        print(f"  {name:16} {len(mesh.triangles):6} tri  {len(self.data):8} bytes cumulative")

    def hero(self, target=(350, 10, 300), span=855, azimuth=-12, elevation=38):
        self.model.update(
            cameras=[
                {
                    "type": "orthographic",
                    "name": "Hero_Camera",
                    "orthographic": {"xmag": span / 2, "ymag": span / 3, "znear": 0.1, "zfar": 3000},
                }
            ]
        )
        pitch = radians(elevation)
        times, translations, rotations = [], [], []
        for i in range(33):
            yaw = radians(azimuth + 9 * (1 - cos(tau * i / 32)))
            times.append(i / 8)
            direction = sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch)
            translations.append([a + b * 1100 for a, b in zip(target, direction)])
            x, y = -pitch / 2, yaw / 2
            rotations.append([sin(x) * cos(y), cos(x) * sin(y), -sin(x) * sin(y), cos(x) * cos(y)])
        time = self.accessor(struct.pack("<33f", *times), len(times), "SCALAR", 5126, min=[0], max=[4])
        channels, samplers = [], []
        for path, array, width in [("translation", translations, 3), ("rotation", rotations, 4)]:
            raw = b"".join(struct.pack(f"<{width}f", *v) for v in array)
            accessor = self.accessor(raw, len(array), f"VEC{width}", 5126)
            channels.append({"sampler": len(samplers), "target": {"node": len(self.nodes), "path": path}})
            samplers.append({"input": time, "output": accessor})
        self.nodes.append(
            {"name": "Hero_Camera", "camera": 0, "translation": translations[0], "rotation": rotations[0]}
        )
        self.model.update(
            animations=[{"name": "Hero_Orbit_4s", "channels": channels, "samplers": samplers}]
        )

    def write(self, path):
        self.model.update(
            scene=0,
            scenes=[{"nodes": list(range(len(self.nodes)))}],
            buffers=[{"byteLength": len(self.data)}],
        )
        raw = json.dumps(self.model, separators=(",", ":")).encode()
        raw += b" " * (-len(raw) % 4)
        header = struct.pack("<4sIII4s", b"glTF", 2, len(raw) + len(self.data) + 28, len(raw), b"JSON")
        path.write_bytes(header + raw + struct.pack("<I4s", len(self.data), b"BIN\0") + self.data)
        print(f"{path.name}: {path.stat().st_size} bytes")
