# Campus models

Guiyang No. 1 High School has two illustrated miniatures. The [model generator](../3d-render/README.md) and reference indexes for [Guanshanhu](guanshanhu/references.md) and [Xingtan Lane](xingtan/references.md) live outside the static site. No reference photos or map imagery are embedded in the models.

Guanshanhu has thirteen GLBs and Xingtan Lane has five. Each has a transparent WebP under `frontend/public/campus-preview/`. The homepage uses its own SVG illustration. Opening a tour requests only that campus's overview and poster. Selecting a stop downloads a detail file that replaces the matching overview group at the same world coordinates. Both overview models embed an orthographic `Hero_Camera` and a four-second `Hero_Orbit_4s` clip. Reset uses the first pose without playing the clip.

All GLBs use `KHR_mesh_quantization` and `EXT_meshopt_compression`. The viewer decodes them locally with the Meshopt decoder bundled with Three.js. The WebP remains available without WebAssembly. The transfer limits are 768 KiB per GLB and 160 KiB per poster. After `pixi run build`, run `pixi run verify-assets` to check all twenty exported files against the originals.

## Xingtan Lane

`/old/tour/` and `/en/old/tour/` open `xingtan-yizhong.glb` and `xingtan-yizhong.webp`. The [17 stops](../frontend/src/scenes/old-campus.ts) are grouped into four visitor areas, each with its own detail file. The model approximates the old campus around 2005. The names of the riverside and square-windowed buildings describe their appearance pending identification.

| File | Overview group | Landmarks |
| --- | --- | --- |
| `xingtan-river.glb` | `zone_river` | Yizhong Bridge, view from the deck, school gate with soffit lettering, riverside building and river walk |
| `xingtan-class.glb` | `zone_class` | Main building, office steps and ribbon sculpture, *Spring Blossoms, Autumn Fruit* fountain, pomegranate sculpture, classroom wings, square-windowed block with lightwell and rear garden |
| `xingtan-field.glb` | `zone_field` | Running track, football pitch and tree-lined walk |
| `xingtan-hall.glb` | `zone_hall` | Gymnasium, relief and gallery, basketball courts and outdoor pool |

## Guanshanhu

`/tour/` and `/en/tour/` open `guiyang-yizhong.glb` and `guiyang-yizhong.webp`. [Sixty-three stops](landmark-inventory.md) in five areas share twelve detail files. All eleven student buildings have numbered viewer labels. Only Residence 4 has a physical number plaque in its detail model. The Yaya Lake shoreline, faculty gallery, Residence 4 walkway, Changhong Boya bronze, medical station entrance, supermarket corner, Central Square sculpture, Yiqun passage, three teaching building names, three badminton courtyards, Yucui Hill trail, science centre entrance, concert hall canopy, academy pavilion and cascades, Li Duanfen portrait, library entrance and sculpture, international courtyard inscription, bilingual entrance walkway, Hall 6 stairs, shop and laundry storefronts, main dining stairs, the school flags at Central Square and the main track, gym exterior stairs, east court railing, track flagpoles, west stand from the football pitch and Mofan Gate (Gate 3) have optional close-ups within their stops.

| File | Overview group | Landmarks |
| --- | --- | --- |
| `guiyang-plaza.glb` | `zone_plaza` | Nanming Gate and Central Square, three school flags, pool with a red arch bridge at each end, *Spring Blossoms, Autumn Fruit* between dandelion fountains south of the flag platform, diamond paving leading to the steps and open passage through Yiqun Building |
| `guiyang-courts.glb` | `zone_courts` | Teaching courtyards with badminton close-ups at Dezhong, Qiyi and Senxun (court counts, planting and placement are illustrative), three-storey glass walkway between Qiyi and Senxun |
| `guiyang-intl.glb` | `zone_intl` | International courtyard and inscription, entrance walkway linking the teaching and dining buildings, exterior stairs to Hall 6, the curved faculty building with a laundry on the left and a shop spanning two bays on the right when viewed from the courtyard, and residences 10 and 11 |
| `guiyang-sport.glb` | `zone_sport` | Daxia Gymnasium, shared forecourt, oval gym and pool with paired exterior stairs, main track, three school flags and Shiyuan Gate |
| `guiyang-history.glb` | `zone_history` | Sloping approach, history wall and Mofan Gate with the school name under its eaves |
| `guiyang-east-sport.glb` | `zone_east-sport` | East track, pitch, lower basketball courts, stairs, tennis courts, Daxia Gate area and the estimated east extension (look east from the track) |
| `guiyang-hill.glb` | `zone_hill` | Yucui Hill trail and stairs, library and centenary sculpture, terraced Science and Arts Centre with twin silver domes and a gabled portico, terrace steps and the Concert Hall with its suspended canopy |
| `guiyang-garden.glb` | `zone_garden` | Zhengben Academy, Bi Garden moon gate, Roots of a Century stone, Li Duanfen bust, pavilion, boardwalk and twin cascades |
| `guiyang-north.glb` | `zone_north` | Yaya Lake, pale stone balustrade, flowering trees, dinosaur sculpture and faculty residence with an open upper gallery |
| `guiyang-residences.glb` | `zone_residences` | Residences 1–9 and the covered walks between 1 and 2 and between 3 and 4 |
| `guiyang-boya.glb` | `zone_boya` | Changhong Boya, the seated bronze and pergola south of Residence 1 |
| `guiyang-services.glb` | `zone_services` | Medical station, Zhongshan Gate approach, dining stairs and Halls 2 and 3, campus supermarket across from the history wall |

The ridge, trees and curbs stay in the base. The hill detail replaces the simplified trail, science centre, concert hall and library. The academy and its four child stops load the garden detail once. The hall and pavilion view and the bronze portrait reuse that model. Switching either view keeps the selected address. The stone by the pond and the silver sculpture outside the library have different models and addresses. Moving from the library to the lake loads the north detail once. Both lake stops share that file. A visit to the residences, the pergola or the dining halls loads only the corresponding file. The international shop and residences 10 and 11 share the international detail. The three teaching courts and their glass walkway load separately. Returning to the library reuses the cached hill detail.

The shareable `#zone=` value identifies a visitor area. Only the selected landmark’s `zone` determines the detail file. The simplified versions of Gates 2, 4 and 5 belong to `east-sport`, `services` and `sport` respectively. Their gatehouses and approach markings load with their surroundings. Returning to an area survey restores the simplified group without discarding the decoded detail.

## Performance budgets

[Chrome Modern Web Guidance](https://developer.chrome.com/docs/modern-web-guidance/get-started) covers responsiveness and loading priorities. Following [web.dev’s performance budget guidance](https://web.dev/articles/performance-budgets-101), we pair file and geometry limits with measurements of requests, load time and frame intervals. These are project-specific limits for both campuses.

| Per GLB | Triangles | Primitives | Uncompressed KiB | Transfer KiB |
| --- | ---: | ---: | ---: | ---: |
| Overview | 90,000 | 40 | 1,984 | 768 |
| Detail | 90,000 | 24 | 1,616 | 768 |

[Shared configuration](../3d-render/budgets.json) sets the same triangle and compressed file limits for overview and detail models. The generator checks the entire uncompressed file. Tests also check the decoded buffer against the same limit. The 96 KiB increase in transfer allowance costs up to 78.6 ms of extra payload time at 10 Mbit/s per file. Keep posters at 160 KiB or less, defer detail until a landmark is selected and reuse each loaded zone. Compare cold loads and repeat visits with `SLOW_GLB=1 pixi run benchmark` and camera movement with `pixi run benchmark-flights`. These lab measurements do not measure field INP.
