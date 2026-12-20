# Campus models

The Guanshanhu campus at Guiyang No. 1 High School is an illustrated miniature. Its [model generator](../3d-render/README.md) and [reference index](guanshanhu/references.md) live outside the static site. No reference photos or map imagery are embedded in the models.

All five GLBs use `KHR_mesh_quantization` and `EXT_meshopt_compression`. The viewer decodes them locally with the Meshopt decoder bundled with Three.js. The WebP remains available without WebAssembly.

The opening pair is `guiyang-yizhong.glb` and its transparent WebP poster. The model embeds an orthographic `Hero_Camera` and a four-second `Hero_Orbit_4s` clip. Reset uses the first pose without playing the clip. [Fifty-five stops](landmark-inventory.md) in five areas share four detail files. Residence numbers are viewer labels only. Neither level of geometry contains dormitory number plaques. The Yaya Lake shoreline, Nanming Square sculpture, three teaching building names, three badminton courtyards, science centre entrance, concert hall canopy, academy pavilion and cascades, library entrance and sculpture, international courtyard inscription, bilingual entrance walkway, Hall 6 stairs, main dining stairs, gym exterior stairs, east court railing, track flagpoles and Mofan Gate (Gate 3) have optional close-ups within their stops. Each additional GLB replaces one matching group at the same world coordinates.

| File | Overview group | Landmarks |
| --- | --- | --- |
| `guiyang-plaza.glb` | `zone_plaza` | Nanming Gate and Nanming Square, pool with a red arch bridge at each end, *Spring Blossoms, Autumn Fruit* between dandelion fountains south of the flag platform, diamond paving leading to Yiqun Building |
| `guiyang-courts.glb` | `zone_courts` | Teaching courtyards with badminton close-ups at Dezhong, Qiyi and Senxun (court counts, planting and placement are illustrative), three-storey glass walkway between Qiyi and Senxun, international courtyard and inscription, entrance walkway linking the teaching and dining buildings, exterior stairs to Hall 6 and residences |
| `guiyang-sport.glb` | `zone_sport` | Daxia Gymnasium, shared forecourt, oval gym and pool with paired exterior stairs, both athletics grounds, lower basketball courts with hoops and stairs, tennis courts with nets, flagpoles, history wall and Mofan Gate with the school name under its eaves |
| `guiyang-hill.glb` | `zone_hill` | Zhengben Academy and its pavilion, boardwalk, twin cascades and bronze bust, library and centenary sculpture, terraced Science and Arts Centre and its stepped link to the Concert Hall, Yaya Lake with its stone railing, dinosaur sculpture and faculty residence on the north bank, medical station, residences and student dining with outdoor stairs |

The shareable `#zone=` value identifies a visitor area. Only the selected landmark’s `zone` determines the detail file. Gates 2, 4 and 5 are illustrative structures in the base mesh. Selecting one also loads the detail for its surroundings.
