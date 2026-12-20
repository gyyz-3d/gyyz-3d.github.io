# Rebuilding the Guanshanhu miniature

Run `pixi install --locked` and `pixi run setup` once at the repository root. Then run `pixi run render` to generate the five GLBs under `frontend/public/campus-preview/`. Python builds the geometry using its standard library and Bun compresses the meshes with the pinned `meshoptimizer` package. To preview a change separately, append `--output /tmp/guanshanhu-preview`. Render the transparent WebP from the same camera and website lighting with `pixi run poster`.

The [reference index](../docs/guanshanhu/references.md) documents the entrance-aligned 700 × 650 plan. Coordinates use that plan's pixels as approximate model units. The footprint extends to z = −42 to include the northern dormitories. Local +x goes right, +z towards the main entrance and +y up. Positive yaw in radians turns +x towards +z. The main track is level. The dining road descends toward Gate 3. Use landscape.grade(x, z) to align ground features on the northwest slope. The terrain heights, occluded paths, decorative planting and dimensions inferred from photographs are illustrative.

| Source | Contents |
| --- | --- |
| `landscape.py` | Base, ridges, roads, vegetation, northern buildings, dining stairs, lake and the lane beneath the glazed walkway |
| `lakeside.py` | Unnumbered building east of No. 9, stone railing, garden and lakeside sculpture |
| `west.py` | Library wings and glazed entrance, curved ribbons and plinth of the centenary sculpture, Zhengben Academy, pavilion, red-railed walk, cascades and bust |
| `architecture.py` | Plaza, entrance, teaching courts and the three glazed levels connecting Qiyi and Senxun |
| `badminton.py` | Blue courts, singles and doubles markings, sagging nets, weighted posts, purple-leaf trees, conifer and lamps |
| `yard_gallery.py` | Inward-facing galleries, hanging plants, lockers, glazed ground floor, raised path and paired stairs along the retaining wall |
| `square.py` | Nanming Square paving, stone books, ginkgo trees, flag terrace, flower pots and garden walk |
| `pool.py` | Transverse pool, red timber bridges, dandelion fountains, white stone panel and cycads |
| `fruit.py` | Split bronze fruit, seeds, stepped basins and arcing water jets at the centre of the pool |
| `dezhong.py` | Stepped east wall at Dezhong, stair windows, recessed window pairs, roof railings and downpipes |
| `building_names.py` | Geometry for the three teaching blocks’ east-facing names and Yiqun Building lettering |
| `international.py` | International courtyard, bilingual inscriptions and gateway lettering, dining halls and residences |
| `intl_bridge.py` | Shared entrance coordinates, two open end walls, short vestibules and the pedestrian deck above the drive |
| `intl_lane.py` | Approach, dining stair and upper doorway, lighting, trees and planters. The stair landing and bridge use the same `LEVEL` |
| `history.py` | Gate apron, lighting, signs, terracotta relief, railings and tree-lined walk on the sports side of the slope |
| `mofan.py` | Gate 3 stone portal, six soffit plaques, pedestrian and vehicle gates, blue-roofed booth and convex mirror |
| `sports.py` | Both sports grounds, Daxia Gymnasium and flagpoles, oval gym and shared drawing helpers |
| `arts.py` | Upper science plaza, planted banks, retaining wall, railings and stairs down to the concert hall |
| `science.py` | Stepped brick wings, two silver domes, entrance lettering, canopy and clipped hedges |
| `concert.py` | Curved foyer, projecting stair bay, canopy cables, roof ribs, blue vault and stage house |
| `mesh.py` | Indexed geometry, orthographic camera, four-second camera track and GLB encoding |
| `build.py` | Zone selection, complexity and size checks, file replacement |
| [`compress-campus.mjs`](../frontend/scripts/compress-campus.mjs) | Mesh compression in the temporary output directory |

Each GLB requires `EXT_meshopt_compression`. The first buffer embeds compressed positions, colours and triangle indices alongside any uncompressed camera tracks. The second buffer describes the decoded layout and carries no extra payload. Compression preserves quantized vertices, triangle order and winding. A triangle may start at a different corner. The generator checks the original geometry budgets and a 640 KiB transfer limit per GLB before replacing any published file.

All groups share one world frame. Each node stores its own position scale and centre for 16-bit normalized vertex coordinates. Preserve these transforms when swapping a low-detail `zone_<name>` node with the scene from `guiyang-<name>.glb`. The `base` node remains visible. Materials use linear vertex colours and flat shading with no source images or external dependencies. Seeded planting keeps repeated builds deterministic on the same Python version.
