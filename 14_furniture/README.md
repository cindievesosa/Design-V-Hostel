# Furniture

Every furniture piece and fixture in the F1 to F5 plans, counted and coded.

- `taxonomy/Furniture_Taxonomy_v1.xlsx` / `.csv`: one row per furniture type (code, category, total, count per floor, size, where it is used, and columns to mark which pieces get a detailed 3D model).
- `taxonomy/Furniture_Every_Piece_v1.csv`: every single piece with its floor and position. `codes.json` holds the code list.
- `Furniture_Layout_Editor_v1.html`: open in a browser to see and move the furniture on each floor plan (`bg_F*.png` are the plan backgrounds, `furniture_F*.json` the pieces).
- `editor/`: builds the editor page. `scripts/`: pulls the pieces out of the floor plan drawings (`raw_F*.json` -> `furniture_F*.json`) and writes the taxonomy.
