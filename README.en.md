# Cidade Latina

**Português:** [README.md](README.md) · **Español:** [README.es.md](README.es.md)

An open-source Blender add-on that generates streets, neighborhoods and hillsides with Brazilian and Latin American identity: terraced houses, two-story houses, local shops, utility poles with tangled wires, sidewalks, vegetation, terrain relief and regional architecture — with no external models or textures required.

Current version: **1.7.0** · Blender **3.6+** · Author: **Vagner Silva Santos**

## Regions

- **Brazil | Inland São Paulo** — a neighborhood with lots, garages, two-story houses, local commerce (bar, grocery store, bakery), poles, wires, sidewalks and trees.
- **Brazil | Hillside favela** — houses on terraces, stairways, passages and vegetation on sloped terrain.
- **Minas Gerais | Ouro Preto**
- **Rio de Janeiro | Paraty**
- **Argentina | La Boca**
- **Brazil | São Paulo**
- **Northeast Brazil | Olinda**
- **Chile | Valparaíso**
- **Colombia | Guatapé**

Each region changes the palette, facades, roofs, entrances and urban details. The same seed reproduces the same street; changing the seed generates a new variation.

## Installation

1. Download the add-on ZIP (`Cidade_Latina_1.7.zip`) or zip the `cidade_latina` folder yourself.
2. In Blender, open **Edit > Preferences > Add-ons > Install from Disk** (newer versions: **Install**).
3. Select the ZIP and enable **Cidade Latina**.
4. In the 3D Viewport, press **N** and open the **Cidade Latina** tab.

## How it works

1. Choose the interface **language**: Portuguese, English or Spanish.
2. Choose the **region**.
3. Adjust the controls:
   - **Lots per side** (or houses per level on the hillside): street/neighborhood size. High values make the scene heavy.
   - **Wall height**, **irregularity** and **floor plan variation**: building proportions and variety.
   - **Shops (%)** and **two-story houses** (Inland São Paulo): the mix of houses and stores.
   - **Street elevation**: curvature, slope strength, undulation and slope reversal; on the hillside favela, also terraces and terrace height.
   - **Vegetation** and **lightweight vegetation**: trees, palm trees and plants; lightweight mode is recommended for large scenes.
   - **Wear (%)**: visual aging of walls and materials.
   - **Seed**: the number controlling variation. Same seed + same settings = same street.
4. Click **Generate or update street**.

The result goes into the **CidadeLatina** collection. Generating again replaces the previously generated parts without deleting the rest of your scene. Objects you move to another collection are preserved.

## Usage tips

- Start with few lots (3–6 per side) to test region and seed; scale up afterwards.
- To export to Unity/Unreal/Godot, select the generated collection and use Blender's FBX/glTF exporter. Large scenes may need optimization (joining meshes, reducing vegetation).
- This is a stylized procedural generator: great for prototypes, environments, composition studies and level-design bases — it does not replace production AAA modeling and PBR textures.

## Code structure

- `cidade_latina/__init__.py` — panel, properties and generation cycle.
- `cidade_latina/idiomas.py` — Portuguese/English/Spanish interface and region list.
- `cidade_latina/interior.py` — Inland São Paulo neighborhood: lots, commerce, street and poles.
- `cidade_latina/encosta.py` — hillside favela: terraces, stairways and passages.
- `cidade_latina/fachadas.py` — regional architecture for the other regions.
- `cidade_latina/urbanismo.py` — lot subdivision, alignment, paving and wires.
- `cidade_latina/relevo.py` — street and terrain elevation profiles.
- `cidade_latina/recursos.py` — primitives, procedural PBR materials and vegetation.

## Contributing

Issues and pull requests are welcome: new regions, geometry fixes, performance improvements and documentation. When proposing a new region, include visual references and explain the typologies (facade, roof, colors, street) that define it.

## License

GPL-3.0-or-later — see [LICENSE](LICENSE). Blender add-ons using the Python API (`bpy`) are distributed under a GPL-compatible license.
