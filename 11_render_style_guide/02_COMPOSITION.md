# 02: Composition rules

All fractions are of the **final sheet**: W × H, 17 × 11 in, 3400 × 2200 px, landscape. They were measured on the reference (`examples/00_final_sheet_page17.jpg`). Treat them as targets, within about ±5 %.

## 1. Camera

| Parameter | Rule | Reference |
|---|---|---|
| Eye height | standing adult, 1.55–1.65 m (5'1"–5'5") | 1.6 m |
| Perspective | **two-point:** the camera is level and verticals are vertical. Frame by lens shift, never by tilting | shift +0.10 to +0.12 (shows more ceiling) |
| Field of view | 55–65° vertical on the plate (wide but not distorted) | ~60° |
| Direction | down the **long axis** of the space, turned 5–15° toward the window wall, so one side is a long receding wall and the other side opens to the light | turned toward the east windows |
| Position | in or just behind the first bay, so a **foreground element** (a planter, a table, a step) enters the frame from a bottom corner | front bed enters bottom-right |

`style.json` → `camera`: `eye`, `target` (same height as eye; the script forces it), `fov`, `shift`, `two_point: true`.

## 2. The frame's zones

```
 ┌───────────────────────────────────────────────────────────────┐
 │  TITLE CORNER            │  CEILING + nearest light fixture    │  top ~30 %: bright, calm,
 │  fades to paper-white    │  slicing in from the top edge       │  light rhythm receding
 │  (quiet: white wall,     │                                     │
 │   ceiling, nothing busy) │                                     │
 ├──────────────┬───────────┴──────────┬──────────────────────────┤  horizon ≈ 0.48 H
 │ quiet side   │  ACCENT FIELD at the │  bright side: windows,   │  middle band: depth,
 │ wall (white, │  end of the view     │  masonry, structure      │  people silhouetted
 │ veiled)      │  people in front     │  rhythm, light shafts    │  against the accent
 ├──────────────┴─────┬────────────────┴──────────────────────────┤
 │ calm blurred floor │  FOREGROUND planting: the densest, most    │  bottom ~40 %: life
 │ with dappled light │  detailed photo layer, cut by the frame    │  and texture
 └────────────────────┴────────────────────────────────────────────┘
```

- **Horizon and vanishing point:** horizon at **0.46–0.50 H**, vanishing point at **0.40–0.48 W** (slightly left of centre, because the camera is turned toward the light side).
- **Accent field:** the end wall (or the terminating plane) occupies roughly the **central third of the width** and the **band from 0.25 H to 0.55 H**. It is the one mid-value coloured plane, and it frames the distant figures.
- **Quiet side:** one long side of the room is a calm, light plane (a white wall, a hedge or a facade). It sits under the fade and the title.
- **Bright side:** the other long side holds the openings, structure rhythm and light. Light shafts come from this side (`--window-side`).
- **Ceiling (or sky):** the brightest plane, about the top 25–30 % of the frame. The nearest light fixture (or branch, canopy edge or awning) cuts in from the top edge, large and out of frame, giving scale and depth. Repeat fixtures recede along the space to the vanishing point.
- **Floor:** calm, blurred and lightly dappled. The aisle leads the eye from the bottom edge to the vanishing point.
- **Foreground:** one big element enters from a **bottom corner, on the side opposite the title.** In the reference it is a planter bed entering bottom-right and running diagonally toward the vanishing point. Its photo planting is the most detailed layer in the image and is cut by the frame edges.

## 3. People

- **Count:** 3–5 for a hall (a child counts). More reads as a crowd; fewer reads as empty.
- **Three depths:**
  1. **Mid-ground hero:** 1 person at **0.30–0.40 W**, standing in the aisle, figure height **≈ 0.24 H**. They are doing the activity (picking fruit, holding a plant). In the reference: a woman in a straw hat and cream shirt, picking tomatoes.
  2. **Mid-distance:** 1 person at **0.55–0.65 W**, height **≈ 0.20 H**, also working (watering with a can).
  3. **Far:** 1–3 small figures near the vanishing point, height **0.08–0.12 H**, reaching up or pointing, silhouetted on the accent field.
- **Nobody in the foreground** is cut by the frame. Nobody faces or walks toward the camera. No one stands in the title corner.
- **Heads:** all standing adult heads sit within ±0.04 H of the horizon (the camera is at eye level). Use this to check scale.
- **Clothes:** muted naturals: cream, denim, olive, rust, terracotta, faded teal. At most **one** strong warm accent (a red or terracotta shirt) in the whole image. Hats and natural hair are welcome.
- **Grounding:** every person has a soft contact shadow, and correct occlusion (behind the beds in front of them, in front of the beds behind them).

## 4. Planting and objects

- Planting fills the containers the model provides: beds, pots, planters. **Never outside them.** The roots line is the soil surface, below the rim.
- **Density increases toward the camera.** Distant beds read as soft green tops. Middle beds show plant shapes. The foreground bed shows individual leaves, stakes and fruit.
- **Variety by row:** each bed is one or two crops (lettuce row, tomato row, pepper row), as in a real kitchen garden. Mix leaf colours (yellow-green, blue-green, red lettuce).
- **Fruit and flowers are the jewels:** small, saturated dots of red, yellow and orange scattered through the green, never in big blocks.
- **Props tell the activity:** a watering can, stakes and string, a crate, a basket. 1–3 props total.

## 5. The title corner

- **Side:** top-left by default (the quiet side). If the quiet side is on the right, use `--fade top-right` and `--side right` for the title.
- **The fade** dissolves the corner fully to the sheet colour inside about **0.42 W × 0.40 H** (an ellipse from the corner), with a veil about 0.4 strong down that edge and along the top.
- **Typography,** in the measurements of the 17 × 11 sheet:
  - Kicker: **Montserrat Bold 12 pt**, ALL CAPS, letter-spacing 5 pt, black, at x 0.8 in, y 0.9 in. Content: `PROGRAM  ·  LEVEL`, with two spaces each side of a middle dot.
  - Title: **Cormorant Garamond Regular 60 pt**, black, at x 0.8 in, y 1.45 in. A short noun phrase starting with "The" ("The Indoor Garden").
  - Subtitle: **Cormorant Garamond Italic 22 pt**, `#333333`, at x 0.8 in, y 2.6 in. One lower-case phrase about what happens there, with no full stop.
- Nothing else is written on the image: no labels, arrows or logos.

## 6. Balance checklist (run it on the thumbnail)

- Squint: the image should be **light overall**. The darkest masses are the foreground soil and the planting at the bottom right.
- **Two diagonals** meet at the vanishing point: ceiling and light fixtures from the top-right, and the foreground bed from the bottom-right.
- The title corner and the foreground corner are **diagonally opposite.**
- The accent field is behind the people, not behind the title.
