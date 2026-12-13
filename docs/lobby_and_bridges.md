# F1 lobby and bridges

## F1 lobby
Folder: [`08_F1_lobby`](../08_F1_lobby)
- Indoor lobby is the strip between the two fire stairs in the centre bar, about 60 ft wide.
- North glass: center-opening telescoping glass panels sliding into hollow timber pockets inside the span (keeps fire stair exits clear). South glass right inside the ruin wall.
- Glass 0 to 9 ft, timber head beam, solid timber transom to 12 ft.
- L-shaped wood reception desk with a 34" ADA section.
- Roof over the indoor lobby: 13 glulam beams 6" x 12" every 5 ft, 3" timber deck.
- Open: window restyle (frameless glass behind a chunky light timber post and beam), options v1.
- Rhino: `model/Lobby_Sliding_Glass_Detail_v2.3dm` (one 15 ft bay, full detail). `Lobby_Sliding_Glass.html` animates the sliding.

## Bridges (substructure = branches)
Folder: [`07_substructure_bridges`](../07_substructure_bridges)
- 5 ft wide CLT bridges, 8" deep, sitting on top of the beams, no supports below, around the trees. A rail line is drawn 4" in from every open edge; it stops at units, doors, cores and walls.
- Hand sketched by Cindi on each floor plan (F2 to F5), then straightened to orthogonal centrelines.
- 5 ft (ADA) ring around each tree trunk; pinch points noted where units come close (min 32" per ADA 403.5.1 for short lengths).
- Modeled in `Design V Site Model_pines_2.1_v12.3dm`, layer "SUBSTRUCTURE (bridges v2, hand sketch)". The older top-floor bridges (v1) are kept but turned off.
