# Build tutorials

Printable step-by-step sheets for every soldering, crimping, wiring and assembly job, written for a first-time builder. Each step has its own page, with a picture and tick boxes. They follow the same format as the [buck carrier bench sheet](../buck-carrier/buck-carrier.pdf).

Work through them in this order:

| # | Sheet | What it covers |
|---|---|---|
| 0 | [Skills](00-skills.pdf) | Stripping, tinning, joints, bare-wire runs, heat shrink, meter, crimping, a practice board |
| 1 | [Main board](01-main-board.pdf) | The 5×7 cm perfboard: T1–T6, R1–R4, C3, copper runs, beep tests |
| 2 | [Lid board](02-lid-board.pdf) | The 4×6 cm LED board: T7, R6, LED1 |
| — | [Buck carrier](../buck-carrier/buck-carrier.pdf) | U2 and U3 on their carrier (built and tested Dec 18) |
| 3 | [Panel connectors](03-panel-connectors.pdf) | GX12 leads, D1 on J1, the 12 V harness (J0, F1, D2), sockets into the wall |
| 4 | [Inserts and mounting](04-inserts-and-mounting.pdf) | All 36 heat-set inserts, then every board into the box |
| 5 | [Power wiring](05-power-wiring.pdf) | P1–P9: carrier, relay, J1, main board, S3 and amp power, first 12 V check |
| 6 | [Signal wiring](06-signal-wiring.pdf) | W1–W10: sensors, leak probe with R5, R8/R9 monitor, relay input, amp, J4 |
| 7 | [Lid and screen](07-lid-and-screen.pdf) | Screen and lid board on the lid, W12 screen cable, W11 LED wires |
| 8 | [Speaker box](08-speaker-box.pdf) | Socket, spade leads, baffle, driver, grille, speaker cable |
| 9 | [Outside cables and first power](09-cables-and-first-power.pdf) | Sensor, pump and leak probe plugs, then power up one piece at a time |

The sheets take their facts from the [wiring guide](../assembly/wiring-guide.md), the [parts list](../parts.md) and the board layouts in [build_boards.py](../diagrams/build_boards.py). If one of those changes, rebuild:

```bash
cd enclosure && uv run python ../docs/tutorials/build.py          # all of them
cd enclosure && uv run python ../docs/tutorials/build.py 01 05    # only these
```

Needs Google Chrome (it prints the pages to PDF).

## Checked against your parts, and not yet

Checked from photos (Dec 19 2026): the S3 screw terminal base's labels, the relay's terminal names, the amp's pin labels, the built buck carrier.

Not confirmed yet. Each sheet tells you to go by what's printed on the part where these matter:

| Item | Where it matters | What's assumed |
|---|---|---|
| GX12 solder-cup pin numbers | Tutorial 3 | Where pin 1 sits in the drawings. Go by the tiny numbers moulded beside each cup. |
| Perfboard printed row letters | Tutorials 1 and 2 | The sheets have you write your own hole names. The letters printed on the boards may run another way. |
| Blue 5.08 mm terminal pins | Tutorial 1 | That they fit the perfboard holes. Test-fit one first. |
| LED height (about 3 mm off the board) | Tutorials 2 and 7 | Worked out from the lid model, then checked by eye in tutorial 7. |
| Screen capacitors | Tutorial 7 | Only fitted if the screen tests showed they're needed. |
| Leak probe on 3.3 V | Tutorial 9 | The dry and wet readings are checked at first power. |

None of the sheets has been followed at the bench yet.

