# Build tutorials

Printable step-by-step sheets for every soldering, crimping, wiring and assembly job, written for a first-time builder. Each step has its own page, with a picture and tick boxes. They follow the same format as the [buck carrier bench sheet](../buck-carrier/buck-carrier.pdf).

Work through sheets 0 to 9 in this order. Sheet 10 is a reference: keep it beside you for sheets 3, 5, 6, 8 and 9. Sheet 11 covers the 12 V input in more detail: use it in place of sheet 3 steps 7 and 8, and sheet 5 step 2.

| # | Sheet | What it covers |
|---|---|---|
| 0 | [Skills](00-skills.pdf) | Stripping, tinning, joints, bare-wire runs, heat shrink, meter, crimping, a practice board |
| 1 | [Main board](01-main-board.pdf) | The 5×7 cm perfboard: T1–T6, R1–R4, C3, copper runs, beep tests |
| 2 | [Lid board](02-lid-board.pdf) | The 4×6 cm LED board: T7, R6, LED1 |
| — | [Buck carrier](../buck-carrier/buck-carrier.pdf) | U2 and U3 on their carrier (built and tested Dec 18) |
| 3 | [Panel connectors](03-panel-connectors.pdf) | GX12 leads, D1 on J1, the 12 V harness (J0, F1, D2), sockets into the wall |
| 4 | [Inserts and mounting](04-inserts-and-mounting.pdf) | All 40 heat-set inserts, with a map of the [box](../assembly/insert-map-box.svg) and the [lid](../assembly/insert-map-lid.svg), then every board into the box |
| 5 | [Power wiring](05-power-wiring.pdf) | P1–P9: carrier, relay, J1, main board, S3 and amp power, first 12 V check |
| 6 | [Signal wiring](06-signal-wiring.pdf) | W1–W10: sensors, leak probe with R5, R8/R9 monitor, relay input, amp, J4 |
| 7 | [Lid and screen](07-lid-and-screen.pdf) | Screen and lid board on the lid, W12 screen cable, W11 LED wires |
| 8 | [Speaker box](08-speaker-box.pdf) | Socket, spade leads, baffle, driver, grille, speaker cable |
| 9 | [Outside cables and first power](09-cables-and-first-power.pdf) | Sensor, pump and leak probe plugs, then power up one piece at a time |
| 10 | [GX12 connectors](10-gx12-connectors.pdf) | Reference for every wire that meets a GX12, by technique (A to F) and by connector. Use it alongside sheets 3, 5, 6, 8 and 9, not after them |
| 11 | [12 V input](11-12v-input.pdf) | Brick to buck carrier: where fuse F1 goes and why, wire lengths, splices P1 to P3 with D2, testing, first power into the bucks |

The sheets take their facts from the [wiring guide](../assembly/wiring-guide.md), the [parts list](../parts.md) and the board layouts in [build_boards.py](../diagrams/build_boards.py). Sheet 4 also draws its insert maps from [enclosure.py](../../enclosure/enclosure.py). If one of those changes, rebuild:

```bash
cd enclosure && uv run python ../docs/tutorials/build.py          # all of them
cd enclosure && uv run python ../docs/tutorials/build.py 01 05    # only these
```

Needs Google Chrome (it prints the pages to PDF).

## Checked against your parts, and not yet

Checked from photos (Dec 19 2026): the S3 screw terminal base's labels, the relay's terminal names, the amp's pin labels, the built buck carrier. Confirmed by the builder (Dec 21 2026): the CQRobot adapter lead is red, black and green.

Not confirmed yet. Each sheet tells you to go by what's printed on the part where these matter:

| Item | Where it matters | What's assumed |
|---|---|---|
| GX12 solder-cup pin numbers | Tutorials 3, 8, 9 and 10 | Where pin 1 sits in the drawings. The cup sides of a socket and its plug are mirror images. Sheets 9 and 10 draw them that way. Go by the tiny numbers moulded beside each cup. |
| GX12 cup and cable opening size | Tutorial 10 | That the plug takes a cable about 4 mm thick, from a similar maker's drawing. Dry fit first. |
| Perfboard printed row letters | Tutorials 1 and 2 | The sheets have you write your own hole names. The letters printed on the boards may run another way. |
| Blue 5.08 mm terminal pins | Tutorial 1 | That they fit the perfboard holes. Test-fit one first. |
| LED height (about 3 mm off the board) | Tutorials 2 and 7 | Worked out from the lid model, then checked by eye in tutorial 7. |
| Screen capacitors | Tutorial 7 | Only fitted if the screen tests showed they're needed. |
| Leak probe on 3.3 V | Tutorial 9 | The dry and wet readings are checked at first power. |
| 12 V wire lengths, and where the fuse holder sits | Tutorial 11 | Worked out from the box drawing. The jack's pigtails and the fuse holder haven't been measured. Lay the parts in the box before trimming. |

None of the sheets has been followed at the bench yet.

