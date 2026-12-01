# Hawk models

Hawk models for the MER99 corridor model, as IFC 4.3 files (schema IFC4X3_ADD2, metres). Each hawk is an `IfcGeographicElement` with `PredefinedType` USERDEFINED and `ObjectType` HAWK, in an `IfcSite`. Each hawk sits at its file's origin point; it is not placed at a site location.

## Carls_hawks_ifc43.ifc

- Source: MER99 saved March 25, 2011.
- Origin: the original source and license of the bird's geometry are not known. The file `eagle_36100037_block.dwg` is named after `eagle_36100037.dwg`, a drawing of 2007.
- Size: 2.32 m wing to wing. The block inserts at scale 304.8, the number of millimetres in a foot, so the block's units are read as feet. A Swainson's hawk spans 117 to 137 cm ([Smithsonian's National Zoo](https://nationalzoo.si.edu/migratory-birds/species-profile-swainsons-hawk)).
- Change: the block's 29 polyface meshes were converted to IFC 4.3, as 29 `IfcTriangulatedFaceSet` items with 17,311 triangles and one brown surface colour.
- Change, December 1, 2026: the hawk is coloured as an adult light-morph Swainson's hawk (*Buteo swainsoni*). Cornell Lab's All About Birds says most Swainson's hawks are light below, and darker birds are up to about 10 percent in the West. Three meshes were split, with no change to the geometry: the body into a brown back and bib and a white belly, and each inner wing, a closed shell, into a dark brown top and white wing linings below, by the direction its triangles face. The file now holds 32 `IfcTriangulatedFaceSet` items.

### Colours

| Part | Items | Colour | RGB | Source |
|---|---|---|---|---|
| Back, bib, head | #28, #46 | Brown | 0.42, 0.26, 0.15 | All About Birds; Montana Field Guide |
| Belly, thighs | #123, #55, #67 | White | 0.93, 0.91, 0.86 | All About Birds; The Peregrine Fund |
| Wing linings | #149, #151 | White | 0.93, 0.91, 0.86 | All About Birds |
| Inner wing, top | #61, #70 | Blackish brown | 0.25, 0.18, 0.13 | HawkWatch International |
| Flight feathers (secondaries, primaries) | #91, #103, #97, #109, #94, #106, #100, #112 | Blackish | 0.13, 0.12, 0.11 | All About Birds |
| Tail | #73, #76 | Grayish brown | 0.48, 0.43, 0.38 | Montana Field Guide |
| Cere, legs | #85, #40, #43 | Yellow | 0.95, 0.78, 0.20 | Birds of PEI |
| Upper bill tip | #82 | Gray-brown | 0.38, 0.35, 0.32 | Birds of PEI |
| Talons | #31, #34 | Black | 0.05, 0.05, 0.05 | Birds of PEI |
| Eyes, mouth | #37, #64, #88, #79, #49, #52, #58 | Brown, as before | 0.55, 0.38, 0.22 | No source read gives these |

The same colours are on the hawk in `merced_sr99_lexo_ifc43_preliminary_r2.ifc` (#254947, building Hawk_Buffer, storey Bird). There Lexocad's export had merged the 29 meshes into one `IfcPolygonalFaceSet`, #254951, which shared the tree's green style #254916. Each of its 17,307 faces matches a triangle of this file exactly, so the faces were split by colour into nine face sets on the same point list, #272259. The tree keeps style #254916.

The head is brown: All About Birds says most males have gray heads and most females brown. The tail's narrow dark bands and broad dark tip band are not modelled.

Sources, read December 1, 2026:

- [Cornell Lab of Ornithology, All About Birds, Swainson's Hawk identification](https://www.allaboutbirds.org/guide/Swainsons_Hawk/id)
- [HawkWatch International, Swainson's Hawk fact sheet](https://hawkwatch.org/raptor-id/raptor-id-fact-sheets/swainsons-hawk/)
- [Montana Field Guide, Swainson's Hawk](https://fieldguide.mt.gov/speciesDetail.aspx?elcode=ABNKC19070)
- [The Peregrine Fund, Swainson's Hawk](https://www.peregrinefund.org/explore-raptors-species/hawks/swainsons-hawk)
- [Birds of PEI, Swainson's Hawk](https://www.birdsofpei.info/p/swainsons-hawk.html)
