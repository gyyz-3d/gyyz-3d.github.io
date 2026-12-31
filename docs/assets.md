# Campus models

Guiyang No. 1 High School has two illustrated miniatures. The private `gyyz-3d/model` project maintains the editable models. The reference indexes for [Guanshanhu](guanshanhu/references.md) and [Xingtan Lane](xingtan/references.md) live outside the static site. No reference photos or map imagery are embedded in the models.

Guanshanhu has 18 GLBs and Xingtan Lane has five. Each has a transparent WebP under `frontend/public/campus-preview/`. The homepage uses its own SVG illustration. Opening a tour requests only that campus's overview and poster. Selecting a stop downloads a detail file that replaces the matching overview group at the same world coordinates. Both overview models embed an orthographic `Hero_Camera` and a four-second `Hero_Orbit_4s` clip. Reset uses the first pose without playing the clip.

All GLBs use `KHR_mesh_quantization` and `EXT_meshopt_compression`. The viewer decodes them locally with the Meshopt decoder bundled with Three.js. The WebP remains available without WebAssembly. Each campus has a 10 MB transfer budget for its overview, poster and all detail models combined. Each compressed GLB has a 768 KB transfer limit. Limits use 1 MB = 1,000,000 bytes and 1 KB = 1,000 bytes. Posters count toward the campus total. After `pixi run build`, run `pixi run verify-assets` to check all 25 exported files against the originals.

Detailed zones store occlusion from 16 directions in vertex colours. Glazing uses a separate highlight and preserves its tint. The shadow camera follows the selected landmark. These details approximate the surrounding light and do not establish the identity or dimensions of a building.

The viewer builds [folded leaves and grass](../frontend/src/scenes/grove-sprays.ts) from centimetre anchors in the Yiqi and Xingtan field models. The [teaching courtyards](../frontend/src/scenes/teaching-yards.ts) retain the northern badminton courts and add four paved parking spaces with wheel stops and a club noticeboard to each southern courtyard. These details are illustrative. They share the lifetime of the selected detail file and require no additional requests. The tour does not load game vehicles or district assets.

## Xingtan Lane

`/old/tour/` and `/en/old/tour/` open `xingtan-yizhong.glb` and `xingtan-yizhong.webp`. The [17 stops](../frontend/src/scenes/old-campus.ts) are grouped into four visitor areas, each with its own detail file. The model approximates the old campus around 2005. The names of the riverside and square-windowed buildings describe their appearance pending identification.

| File | Overview group | Landmarks |
| --- | --- | --- |
| `xingtan-river.glb` | `zone_river` | Yizhong Bridge, view from the deck, school gate with soffit lettering, riverside building and river walk |
| `xingtan-class.glb` | `zone_class` | Main building, office steps and ribbon sculpture, *Spring Blossoms, Autumn Fruit* fountain, pomegranate sculpture, classroom wings, square-windowed block with lightwell and rear garden |
| `xingtan-field.glb` | `zone_field` | Running track, football pitch and tree-lined walk |
| `xingtan-hall.glb` | `zone_hall` | Gymnasium, relief and gallery, basketball courts and outdoor pool |

## Guanshanhu

The lightweight export contains the campus only. MixC, the buildings across the road and nearby streets belong to the game asset inventory. The game imports the same 18 Guanshanhu files and its own additional layers separately. Model sources and Blender projects stay outside both public repositories.

The entrance-aligned plan is 700 × 650 units. Its axes run right (+x), up (+y) and toward the main entrance (+z). The northern residences reach z = −42. A unit is an illustration coordinate, not a surveyed metre.

`/tour/` and `/en/tour/` open `guiyang-yizhong.glb` and `guiyang-yizhong.webp`. [81 stops](../frontend/src/scenes/guiyang-campus.ts) in five areas share 17 detail files. See the [coordinate index](landmark-inventory.md) for camera targets. All eleven residences have labels in the viewer. Only Residence 4 has a number plaque on the model.

| File | Overview group | Landmarks |
| --- | --- | --- |
| `guiyang-plaza.glb` | `zone_plaza` | Nanming Gate, Central Square, three school flags, diamond paving, steps and open passage through Yiqun Building |
| `guiyang-spring-fruit.glb` | `zone_spring-fruit` | *Spring Blossoms, Autumn Fruit*, the pool south of the flag platform, twin red arch bridges and dandelion fountains |
| `guiyang-yiqi.glb` | `zone_yiqi` | 逸栖晓月, a pavilion in a wooded clearing |
| `guiyang-zhuguang.glb` | `zone_zhuguang` | 筑光早樱, a paved walk lined with cherry blossoms, round planting beds and a hedge along the fence |
| `guiyang-courts.glb` | `zone_courts` | Teaching courtyards with badminton close-ups at Dezhong, Qiyi and Senxun (court counts, planting and placement are illustrative), three-storey glass walkway between Qiyi and Senxun |
| `guiyang-intl.glb` | `zone_intl` | International courtyard and inscription, entrance walkway linking the teaching and dining buildings, exterior stairs to Hall 6, the curved faculty building with a laundry on the left and a shop spanning two bays on the right when viewed from the courtyard, and residences 10 and 11 |
| `guiyang-sport.glb` | `zone_sport` | Daxia Gymnasium, shared forecourt, oval gym and pool with paired exterior stairs, main track, three school flags and Shiyuan Gate |
| `guiyang-history.glb` | `zone_history` | Sloping approach, history wall and Mofan Gate with the school name under its eaves |
| `guiyang-east-sport.glb` | `zone_east-sport` | East track, pitch, lower basketball courts, stairs, tennis courts, Daxia Gate area and the estimated east extension (look east from the track) |
| `guiyang-hill.glb` | `zone_hill` | Yucui Hill trail and stairs, terraced Science and Arts Centre with twin silver domes and a gabled portico, terrace steps and the Concert Hall with its suspended canopy |
| `guiyang-centenary.glb` | `zone_centenary` | Library, glazed entrance and centenary sculpture on the forecourt |
| `guiyang-garden.glb` | `zone_garden` | Zhengben Academy, Roots of a Century stone, Li Duanfen bust, pavilion, boardwalk and twin cascades |
| `guiyang-bi-garden.glb` | `zone_bi-garden` | Bi Garden moon gate, flowering trees and the landing in front of the gate |
| `guiyang-north.glb` | `zone_north` | Yaya Lake, pale stone balustrade, flowering trees, dinosaur sculpture and faculty residence with an open upper gallery |
| `guiyang-residences.glb` | `zone_residences` | Residences 1–9 and the covered walks between 1 and 2 and between 3 and 4 |
| `guiyang-boya.glb` | `zone_boya` | Changhong Boya, the seated bronze and pergola south of Residence 1 |
| `guiyang-services.glb` | `zone_services` | Medical station, Zhongshan Gate approach, dining stairs and Halls 2 and 3, campus supermarket across from the history wall |

The base retains the ridge, background trees and curbs. Stops in the same group reuse one download. Moving from the academy to the pavilion reuses `garden`. Selecting the moon gate loads `bi-garden`. Returning to the academy reuses `garden`. The library and the sculpture in front of it share `centenary`.

The shareable `#zone=` value identifies a visitor area. Only the selected landmark’s `zone` determines the detail file. The simplified versions of Gates 2, 4 and 5 belong to `east-sport`, `services` and `sport` respectively. Their gatehouses and approach markings load with their surroundings. Returning to an area survey restores the simplified group without discarding the decoded detail.

## Performance budgets

[Shared limits](../frontend/tests/model-budgets.json) apply to compressed model files and each complete campus. Triangle counts, primitive counts, decoded sizes and cold loads are performance measurements. The loader still validates each indexed triangle mesh and its compressed buffers. It defers detail until a landmark is selected and reuses loaded zones.

Compare cold loads and repeat visits with `SLOW_GLB=1 pixi run benchmark` and camera movement with `pixi run benchmark-flights`. These lab measurements do not measure field INP.
