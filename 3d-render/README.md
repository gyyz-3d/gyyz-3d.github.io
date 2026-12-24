# Rebuilding the campus miniatures

Run `pixi install --locked` and `pixi run setup` once at the repository root. Run `pixi run render` after geometry changes. It generates one overview per campus, 17 Guanshanhu detail GLBs and four Xingtan Lane detail GLBs under `frontend/public/campus-preview/`. Python builds the geometry using its standard library and Deno compresses the meshes with the pinned `meshoptimizer` package. To preview a change separately, append `--output /tmp/gyyz-preview`.

When an overview changes, run `pixi run poster` to regenerate both transparent WebPs with the viewer's cameras and lighting. The poster script reads the public directory even after a preview build. Install Chromium with `pixi run browser` before the first run. Commit the generator and updated [assets](../docs/assets.md) together.

## Guanshanhu · [guanshanhu/](guanshanhu/)

The [reference index](../docs/guanshanhu/references.md) documents the entrance-aligned 700 × 650 plan. Coordinates use that plan's pixels as approximate model units. The footprint extends to z = −42 to include the northern dormitories. Local +x goes right, +z towards the main entrance and +y up. Positive yaw in radians turns +x towards +z. The main track is level. The dining road descends toward Gate 3. Use landscape.grade(x, z) to align ground features on the northwest slope. The terrain heights, occluded paths, decorative planting and dimensions inferred from photographs are illustrative.

| Source | Contents |
| --- | --- |
| `__init__.py` | Terrain assembly and zone selection |
| `solids.py` | Remove triangles enclosed in opaque boxes within a detailed mesh outside the plaza and east sports zones. Run `pixi run python -B -m unittest discover -s 3d-render` to check rotated and open boxes, the slope at Gate 3, the international storefronts, Hall 6 landing, trail edges, terrace stairs, science portico and the moon gate, stone, academy and bronze inscriptions. |
| `landscape.py` | Base, ridges, roads, vegetation, interchangeable forest path, Zhongshan Gate approach, lake and the lane beneath the glazed walkway |
| `lakeside.py` | Faculty residence east of No. 9, stone railing, garden and lakeside sculpture |
| `residences.py` | Residences 1–9, white covered walks, courtyard paving and the sign and open door at Residence 4 |
| `boya.py`, `boya_statue.py` | Changhong Boya lawn south of Residence 1, flowering trees, vine pergola, stone benches and the seated bronze |
| `dining.py` | Dining buildings, upper landing with Hall 2, the supermarket facing the history wall and Hall 3 around the corner |
| `clinic.py` | Two-storey medical station, glazed end, trellis, entrance and paved approach |
| `west.py` | Library and centenary sculpture in `centenary`, academy grounds, pavilion and cascades in `garden`, and the moon gate landing in `bi-garden` |
| `academy_hall.py` | Zhengben Academy gable, right-to-left brush lettering, half-open lattice doors and paired pendant lanterns |
| `garden_planting.py` | Maples, pruned pine, shrubs, waterside foliage, stepping stones, lamps and the garden crossing |
| `garden_gate.py` | Bi Garden moon gate, fan-shaped tablet, fretwork, tiled eaves and flowering branches |
| `garden_bust.py` | Li Duanfen bronze, high collar, knotted fastenings, beard, hand-held scroll and recessed name panel |
| `garden.py` | Roots of a Century stone with vertical brush lettering, ginkgo, reeds, floating leaves and koi |
| `architecture.py` | Central Square, Yiqun facade and passage, teaching courts and the Qiyi–Senxun glass walkway. `spring_fruit` places the fountain and sculpture on the same axis as the square in a separate model |
| `badminton.py` | Blue courts, singles and doubles markings, sagging nets, weighted posts, purple-leaf trees, conifer and lamps |
| `yard_gallery.py` | Inward-facing galleries, hanging plants, lockers, glazed ground floor, raised path and paired stairs along the retaining wall |
| `school_flag.py`, `flag_crest.json` | Two-sided school flags for both platforms. The crest uses indexed red triangles traced from the supplied 400 × 400 seal. Coordinates start at the upper left. The white fabric shows through the cutouts. |
| `square.py` | Central Square paving, stone books, ginkgo trees, flag terrace, flower pots and garden walk |
| `pool.py` | Pool with green reflections, two red timber bridges, dandelion fountains, white stone panel and cycads |
| `yiqi.py` | 逸栖晓月, a model of the pavilion with tiled eaves, turned posts and benches. The six-sided plan is an estimate |
| `zhuguang.py` | 筑光早樱, a paved walk, iron fence, circular beds and clusters of pale cherry blossoms |
| `dezhong.py` | Stepped east wall at Dezhong, stair windows, recessed window pairs, roof railings and downpipes |
| `building_names.py` | Teaching block names and Yiqun lettering. The rooftop strokes use the 570 × 136 close-up as coordinates. The flag reuses the six letters with its own spacing, omitting the frames and signature. |
| `international.py` | International courtyard, bilingual inscriptions and gateway lettering, dining halls, residences and the curved faculty building with its ground-floor shop and laundry |
| `intl_bridge.py` | Shared entrance coordinates, two open end walls, short vestibules and the pedestrian deck above the drive |
| `intl_lane.py` | Approach, dining stair and upper doorway, lighting, trees and planters. The stair landing and bridge use the same `LEVEL` |
| `gates.py` | Paired overview and detail versions of Gates 2, 4 and 5, aligned to the road surface in the east sports, services and west sports meshes |
| `history.py` | Gate apron, lighting, signs, terracotta relief, railings, sloping kerbs with two road openings and tree-lined walk on the sports side of the slope |
| `mofan.py` | Gate 3 stone portal, six soffit plaques, pedestrian and vehicle gates, blue-roofed booth and convex mirror |
| `sports.py` | Both sports grounds, the bowed west stand guardrail, four light towers, Daxia Gymnasium and flagpoles, and the two shells of the shared gym and pool roof |
| `east.py` | Inferred east extension, street elevations, approach and mesh fence after 吴昊俣 (qualiawu) |
| `arts.py` | Upper science plaza, planted banks, retaining wall, railings and stairs down to the concert hall |
| `science.py` | Stepped brick wings, two silver domes, entrance lettering, opening sashes and clipped hedges |
| `portico.py` | Science entrance piers, gable, two-line inscription, signature and simplified reliefs |
| `concert.py` | Curved foyer, projecting stair bay, canopy cables, roof ribs, blue vault and stage house |

## Xingtan Lane · [xingtan/](xingtan/)

The [old campus](../docs/xingtan/references.md) depicts the peninsula around 2005. Local +z points from the main building towards the gate and river, +x towards the gym and +y up. The campus surface is at y = 0. The lower promenade and Nanming River sit below it. Use `BANK`, `BRIDGE` and `WATER` in `__init__.py` to align changes at the riverfront. The overview uses `HERO` there. Area and landmark cameras are in [old-campus.ts](../frontend/src/scenes/old-campus.ts).

| Source | Contents |
| --- | --- |
| `__init__.py` | River, weir, embankment, promenade, planting, approach and zone assembly |
| `bridge.py` | Yizhong Bridge arches, deck, railings and lamps |
| `gate.py` | Flat canopy, six soffit plaques spelling 贵阳第一中学 with the simplified glyphs from `facade.py`, sliding gate, entrance apron and the angled riverside building |
| `school.py` | Stepped wings, arched windows, motto, office entrance, lightwell, rear buildings and garden |
| `forecourt.py` | Twin stairways, ribbon sculpture, flagstaff, relief, planting and the diamond pool with a silver version of the fruit from `fruit.py` |
| `field.py` | Running track, football pitch, forked tree-lined walk and triangular gardens |
| `sports.py` | Gymnasium and relief, basketball courts, outdoor pool and canopy |

## Shared export

| Source | Contents |
| --- | --- |
| `fruit.py` | Split pomegranate and stepped basins. Guanshanhu adds polished bronze, rounded seeds and arcing jets. Xingtan Lane uses the dry silver version |
| `court.py` | Shared paths, surface markings, football goals and basketball equipment |
| `facade.py` | Shared coordinate frame, contact shadows, relief lines, upright and soffit lettering and school motto |
| `flags.py` | Flag cloth and emblems for the old forecourt |
| `mesh.py` | Indexed geometry, orthographic camera, four-second camera track and GLB encoding |
| `build.py` | Campus assembly, complexity and size checks, file replacement |
| [`compress-campus.mjs`](../frontend/scripts/compress-campus.mjs) | Mesh compression in the temporary output directory |

Each GLB requires `EXT_meshopt_compression`. The first buffer embeds compressed positions, colours and triangle indices alongside any uncompressed camera tracks. The second buffer describes the decoded layout and carries no extra payload. Compression preserves quantized vertices, triangle order and winding. A triangle may start at a different corner. The generator and frontend tests share [budgets.json](budgets.json). Each overview and each detail model can contain up to 90,000 triangles. Overview and detail limits are respectively 40 and 24 primitives, and 1,984 and 1,616 KiB before compression. Every compressed GLB must fit in 768 KiB before any published file is replaced. See the [measurement policy](../docs/assets.md#performance-budgets).

All groups within a campus share one world frame. Each node stores its own position scale and centre for 16-bit normalized vertex coordinates. Preserve these transforms when swapping a low-detail `zone_<name>` node with the scene from `guiyang-<name>.glb` or `xingtan-<name>.glb`. The `base` node remains visible. Materials use linear vertex colours and flat shading with no source images or external dependencies. Seeded planting keeps repeated builds deterministic on the same Python version.
