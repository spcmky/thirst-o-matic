# Thirst-O-Matic wiring guide

This guide covers each board, each hole and each wire. It assumes you know what flux and tinning are, but haven't soldered much yet.

- Parts and reference designators (U1, K1, R1, ...): [parts list](../parts.md)
- Where everything sits in the box: [box-layout.svg](box-layout.svg)
- 1:1 paper template of the box floor and lid underside, to test-fit boards before printing: [paper-template.pdf](paper-template.pdf). Print at 100 % / Actual size and check the 100 mm bar. Rebuild: `cd enclosure && uv run python ../docs/assembly/build_templates.py`
- Full circuit: [wiring-schematic.svg](../diagrams/wiring-schematic.svg)
- Step-by-step build card (printing, inserts, first power-up): [assembly.html](assembly.html)
- Printable beginner tutorials, one step per page, for every job in this guide: [tutorials](../tutorials/README.md)

---

## Part 1: The big picture

### What goes on which board

Short answer: you solder parts to **two perfboards**, plus a simple **buck carrier** that holds U2 and U3. You don't solder anything to the ESP32-S3.

| Thing | How it's mounted | Soldered to a perfboard? |
|---|---|---|
| **U1 ESP32-S3** | Plugs into its own Lonely Binary **screw-terminal breakout** (from the 3-pack). The breakout screws to 4 standoffs in the box. Every wire to the S3 goes under a screw on that breakout, labelled by GPIO number. | **No. Never solder the S3.** |
| **Main board** (5×7 cm, 24×18 holes) | 4 standoffs in the box, M2×6 into M2 inserts | Yes: T1–T6 screw terminals, R1–R4, C3 |
| **Lid board** (4×6 cm, 20×14 holes) | 2 posts on the lid underside (diagonal corners), M2×8 into M2 inserts | Yes: LED1, R6, T7 |
| K1 relay module | 4 standoffs, M2×6 + M2 washers (its holes are 3 mm) into M2 inserts | No. Wires go to its own terminals |
| U2 / U3 MP1584 bucks | Stand ~2.5 mm up on the **buck carrier** (4×6 cm perfboard), side by side, IN ends toward J0. Four 2-pin 2.54 mm header pieces per buck, plastic flat on the board; the pads fit the 0.1" grid (dry fitted Dec 17). Step by step: [buck carrier bench sheet](../buck-carrier/buck-carrier.pdf). Carrier: 4 standoffs, M2×6 into M2 inserts. | Yes, to the carrier: each buck gets its own 2-pin green 2.54 mm terminal for IN and for OUT (4 in all). No shared nets on the carrier. |
| U4 MAX98357A amp | 2 standoffs (its own holes, M2×6 into M2 inserts) + a rest post under the header edge | No. Wires go to their own pads/terminals |
| DSP1 touchscreen | 4 posts in the lid, M2×6 + M2 washers (its holes are 3 mm) into M2 inserts | No. 14-pin header, Dupont leads |
| R5, R8, R9 | Legs straight under S3 breakout screws, sleeved in heat shrink | No |
| D1 | Soldered across the J1 GX12 solder cups | No |
| C2 | Soldered on the buck carrier (4×6 cm perfboard), right across U2's OUT pins, stripe to OUT− | Yes, to the carrier |
| D2 | Soldered into the 12 V input splice after F1 | No |

### How many boards

**9 boards** in the controller:

- **3 perfboards you solder:** the main board (5×7 cm), the lid board (4×6 cm) and the buck carrier (4×6 cm, also holds C2).
- **6 ready-made boards you only wire to:** U1 ESP32-S3 on its screw-terminal breakout, K1 relay, U2 and U3 MP1584 bucks, U4 MAX98357A amp, DSP1 touchscreen.
- The only soldering on ready-made boards is to the pads on the bucks and the amp.

### In the box vs on the lid

| Where | What |
|---|---|
| Box floor | U1 S3 breakout (top-left, see [box-layout.svg](box-layout.svg)), main board, K1 relay, buck carrier (U2, U3), U4, panel connectors J0–J5 on the bottom wall |
| Lid (underside) | DSP1 touchscreen on 4 posts (**M2×6 + washer only**), lid board on 2 posts (M2×8) with the LED |

- Only wires cross from box to lid: **11 display wires (W12)** and **2 lid-board wires (W11)**.
- Leave a slack loop in both so the lid can open.
- The display end uses Dupont female plugs, so the lid can be unplugged.

### Spare perfboards: practise first

You have far more perfboards than you need (two packs of the Rindion 32-piece kit plus one more pack). Use one as a scrap board before the real thing:

1. Solder 5–10 resistor legs into holes. Aim for a shiny, cone-shaped joint on each.
2. Lay one bare-wire run along a row and solder it at every hole it passes.
3. Beep it end to end with the multimeter.
4. Make a deliberate bridge between two holes, then clean it off. You'll need that skill later.

### How holes are named

Every hole has a name: **row letter + column number**. `C2` means row C, column 2.

| Board | Columns | Rows | Corner A1 | Notes |
|---|---|---|---|---|
| Main | 1–24, left → right | A–R, top → bottom | Top-left | T1–T4 run along the top edge |
| Lid | 1–20, left → right | A–N, top → bottom | Top-left | |

The Rindion boards have pads on **both sides**, so you choose which side is which:

- **Parts side:** pick one side. Write the column numbers and row letters along its edges with a fine marker. Hole names are always read from this side.
- **Copper side:** the other side. This is where the bare-wire runs go.
- **Flipping:** when you turn the board over left-to-right, column 1 ends up on the **right**. The copper-side view in the SVGs is already mirrored to match.
- **Legs:** every part goes in from the parts side and gets soldered on the copper side.

### Fitting a part to the board

1. Push the legs through from the parts side into the named holes.
2. Check the part sits flat against the board.
3. Flip the board. Bend each leg over flat in the direction of the run it starts (see the copper-run tables).
4. Touch the iron to both the pad and the leg. Feed in solder until it flows around the leg, then pull the solder away and then the iron.
5. Trim the leftover leg to under 3 mm. The box leaves only 3 mm under each board. Keep the offcuts, since they make good short bare-wire runs.

---

## Part 2: Main board (5×7 cm, 24×18)

Diagram: [perfboard-main.svg](../diagrams/perfboard-main.svg)

![Main perfboard, parts side and mirrored copper side, hole by hole](../diagrams/perfboard-main.svg)

### Parts (parts side)

| Part | Value / type | Holes | Orientation |
|---|---|---|---|
| T1 | 2-pin blue 5.08 mm screw terminal | C2 = +5V, C4 = GND | Wire openings face top edge |
| T2 | same | C6 = +5V, C8 = GND | Top |
| T3 | same | C10 = +5V, C12 = GND | Top |
| T4 | same | C16 = GPIO5 signal, C18 = GPIO6 signal | Top |
| T5 | 3-pin blue 5.08 mm | P3 = +5V, P5 = OUT, P7 = GND | Openings face bottom edge |
| T6 | 3-pin blue 5.08 mm | P17 = GND, P19 = OUT, P21 = +5V | Bottom. Mirror of T5, on purpose |
| R1 | 4.7k (yellow-violet-red-gold) | I9, I14 | Lying flat, horizontal. Body bridges over the GND wire in column 12; legs don't touch it |
| R2 | 10k (brown-black-orange-gold) | J14, N14 | Vertical |
| R4 | 10k | J17, N17 | Vertical |
| R3 | 4.7k | J19, N19 | Vertical |
| C3 | 470 µF 25 V electrolytic | Long leg (+) G2, striped leg (−) G4 | Polarity matters |

- T1, T2 and T3 sit side by side. Blue terminals from the same series slide or butt together.
- If the terminal pins look too fat for the holes, test one first (see [Not known yet](#not-known-yet)). Don't force it.

### Copper-side bare-wire runs

Solder at **every hole** the wire passes. `→` means a straight run along a row or column.

| Net | Run |
|---|---|
| +5V | A2 → A24 (whole top row) |
| +5V | A2 → C2, A6 → C6, A10 → C10 (short drops to each + screw) |
| +5V | C2 → P2 → P3 (down column 2, then one hole right to T5 +5V; passes C3's + leg at G2) |
| +5V | A24 → P24 → P21 (down column 24, then left along row P to T6 +5V) |
| GND | C4 → E4, C8 → E8, C12 → E12 (drops), then E4 → E12 (row E) |
| GND | E4 → G4 (C3 − leg) |
| GND | E12 → R12 (column 12, top to bottom: the **GND spine**) |
| GND | R7 → R17 (bottom row) |
| GND | P7 → R7 (T5 GND) |
| GND | N17 → R17 (R4 bottom leg, and T6 GND at P17) |
| GND | N12 → N14 (R2 bottom leg) |
| S1 raw out (5 V) | P5 → I5 → I9 (T5 OUT up to R1's left leg) |
| SENS1 → GPIO5 | I14 → I16 → C16 (R1/R2 junction to T4), plus I14 → J14 (to R2 top leg) |
| S2 raw out | P19 → N19 (T6 OUT to R3 bottom leg) |
| SENS2 → GPIO6 | J17 → J19 (R4/R3 junction), J18 → C18 (to T4) |

The script that draws the SVG checks two things: no hole carries two different nets, and no two different nets sit in neighbouring holes (except the pins of a single part).

### Build order

1. **Mark the edges** of the parts side: columns 1–24, rows A–R.
2. **Test-fit one blue terminal.** If it won't go in, stop and sort that out first.
3. **Solder the 6 terminals** (T1–T6). Usually you'd fit the tallest parts last. Here the terminals go first because they set the layout.
4. **Fit R1–R4.** Resistors work either way round.
5. **Fit C3.** Polarity matters: stripe = −, into **G4**.
6. **Bend each leg flat** along the run it starts, solder, trim.
7. **Lay the bare-wire runs.** Do the long ones first, in this order: row A, column 2, column 24, row E, column 12, row R. Then the short ones.
   - Use solid bare tinned wire or resistor-leg offcuts.
   - No bare wire? Strip solid-core 22 AWG.
8. **Beep-test** (multimeter continuity mode). See the table below.
9. **Look for solder bridges** between neighbouring pins (for example P3–P5–P7). Scrape any off with a knife.

### Main board beep tests

| Probe A | Probe B | Expect |
|---|---|---|
| T1 +5V | T2 +, T3 +, T5 +5V (P3), T6 +5V (P21) | Beep |
| T1 GND | Every other GND screw | Beep |
| Any +5V | Any GND | **No beep** |
| T5 OUT | R1 left leg | Beep |
| T6 OUT | R3 bottom leg | Beep |
| T4 left screw | R1/R2 junction | Beep |
| T4 right screw | R3/R4 junction | Beep |

---

## Part 3: Lid board (4×6 cm, 20×14)

Diagram: [perfboard-lid.svg](../diagrams/perfboard-lid.svg)

![Lid perfboard, parts side and mirrored copper side, hole by hole](../diagrams/perfboard-lid.svg)

### Parts (parts side)

| Part | Holes | Notes |
|---|---|---|
| LED1 5 mm | Long leg (+) **M10**, short leg / flat side (−) **M11** | Leave the legs long so the dome reaches the lid hole. The LED centre sits in column 10½, row M, which matches the lid hole. |
| R6 220 Ω (red-red-brown-gold) | L3, L7 | Either way round |
| T7 2-pin green 2.54 mm terminal (or 2-pin JST-XH header) | I2 = GND, J2 = LED | Openings face left edge |

### Copper-side runs

| Net | Run |
|---|---|
| GND | I2 → I15 → M15 → M11 (LED −) |
| LED | J2 → L2 → L3 (to R6) |
| LED | L7 → M7 → M10 (R6 to LED +) |

### Lid board beep tests

| Probe A | Probe B | Expect |
|---|---|---|
| I2 | M11 | Beep |
| J2 | L3 | Beep |
| L7 | M10 | Beep |

---

## Part 4: The ESP32-S3: where it is and how it talks to the screen

Diagram: [s3-hookup.svg](../diagrams/s3-hookup.svg)

![ESP32-S3 hookup: every screw on the breakout and what lands on it](../diagrams/s3-hookup.svg)

### Where it is

- The S3 plugs into its screw-terminal breakout.
- The breakout screws to 4 standoffs at the **top-left of the box floor**.
- **Never solder the S3.** Every wire goes under a breakout screw.

The bottom of the diagram shows the stack in an end view. From the floor up:

| Layer | What it is |
|---|---|
| Box floor | 2.4 mm, printed |
| Standoff | 6 mm post, printed as part of the box, one under each corner |
| Heat-set insert | M3, pressed into the top of each standoff |
| Breakout PCB | Screwed down with 4 × M3 × 6 + washers into the inserts (its holes are 4.8 mm) |
| Screw terminals | Along both long edges of the breakout. Stripped, tinned wire goes in from the outside. |
| Female headers | On the breakout, under the S3's two pin rows |
| ESP32-S3 board | Pushed into the headers. Pull straight up to remove it. |

### Screw order

As printed beside each screw on the Lonely Binary ESP32-S3 screw terminal base (checked from a photo, Dec 19 2026). FPC socket end at the top, USB end at the bottom.

| Column | Top → bottom |
|---|---|
| Left | 3V3, GND, GPIO5, 6, 7, 15, 16, 17, 8, 9, 10, 11, 12, 13, 14 |
| Right | 5V, GND, GPIO1, 2, 42, 41, 40, 39, 38, 4, 48, 47, 21, 20, 19 |

- Only **one 3V3, one 5V and two GND** screws. No screw for GPIO 0, 3, 18, 35–37, 45, 46, RST, TX or RX.
- **At most two wires (or resistor legs) per screw.** That's why the display's power and the lid LED's ground go to the main board, not the S3.

### How it talks to the screen

The screen does three separate jobs, each on its own set of wires:

| Job | Bus | S3 pins |
|---|---|---|
| Drawing the picture | SPI | GPIO12 SCK (clock), GPIO11 MOSI (data), GPIO10 CS (chip select), GPIO9 RS (data/command), GPIO8 reset |
| Reading touches | I²C | GPIO17 SDA, GPIO16 SCL to the touch chip (FT6336U, address 0x38). GPIO21 resets it. |
| Backlight | PWM | GPIO14 dims it |

- **Power:** display VCC to main board **T2 +5V**, GND to **T2 GND**, each twisted with the wire to the S3. Same 5 V rail; the S3's single 5V screw is already full.
- The module makes its own 3.3 V.
- **Only if the screen tests needed them:** solder the 0.1 µF and 470 µF (+ to VCC) across the VCC and GND pin joints on the back of the display's board, and run any second ground wire from the GND pin joint to main board **T1 GND** (the only GND screw with room).

### Display header (W12)

Pin 1 first, as printed next to the header. If the order on your module differs, go by the printed names.

| DSP1 pin | Name | Lands on |
|---|---|---|
| 1 | VCC | Main board T2 +5V |
| 2 | GND | Main board T2 GND |
| 3 | LCD_CS | GPIO10 |
| 4 | LCD_RST | GPIO8 |
| 5 | LCD_RS | GPIO9 |
| 6 | SDI (MOSI) | GPIO11 |
| 7 | SCK | GPIO12 |
| 8 | LED | GPIO14 |
| 9 | SDO (MISO) | Leave empty |
| 10 | CTP_SCL | GPIO16 |
| 11 | CTP_RST | GPIO21 |
| 12 | CTP_SDA | GPIO17 |
| 13 | CTP_INT | Leave empty |
| 14 | SD_CS | Leave empty |

---

## Part 5: Every wire in the box

### Wire types and prep

| Use | Wire |
|---|---|
| 12 V and 5 V power inside the box | 22 AWG red / black, ends tinned. It has to fit the green 2.54 mm terminals on the buck carrier. |
| Pump and speaker (J1, J4) | 20 AWG 2-core, including the short leads from the sockets into the box |
| Sensors and leak probe (J2, J3, J5) | 22 AWG 3-core |
| Signals | 22–26 AWG |
| Display header | Dupont female ends, so the lid unplugs |

- **Screw terminals:** strip 6–7 mm. Twist the strands and tin them lightly, or crimp on a ferrule.
- **Two wires (or a wire and a leg) on one S3 breakout screw:** twist them together first, then clamp. Example: R5's leg and the J5 pin 3 wire on GPIO7.
- **Resistors at the S3:** legs go straight under the screws, each leg sleeved in heat shrink so it can't touch a screw it crosses (see W6, W7).

### Before any power wiring

Set **both** MP1584 bucks to **5.1 V** with nothing connected. Do this before P4–P9. A buck straight out of the bag can put out far more than 5 V.

### Power wires

The numbers are just for ticking off.

U2 and U3 sit on the buck carrier. Each buck's IN and OUT have their own 2-pin terminal there, wired only to that buck's pins (C2 also sits across U2's OUT), so the nets below and the star ground are unchanged. Green 2.54 mm terminals are fine for this current (pump 0.18 A; whole input under 1 A).

| # | From | To | Wire | Note |
|---|---|---|---|---|
| P1 | J0 DC jack + pigtail | F1 fuse holder lead | As is | Find the + pigtail with the meter, brick plugged in. Solder + heat shrink. |
| P2 | F1 other lead | U2 IN+ and U3 IN+ (two red wires) + D2 striped leg | 22 AWG red | One soldered splice, heat-shrunk |
| P3 | J0 − pigtail | U2 IN− and U3 IN− (two black wires) + D2 plain leg | 22 AWG black | **Star ground** point |
| P4 | U2 OUT+ terminal (buck carrier) | C2 + leg, relay DC+, relay COM screw | 22 AWG red, Y-spliced near the relay | C2 1000 µF soldered on the carrier right across U2's OUT pins, stripe to OUT− |
| P5 | U2 OUT− terminal (buck carrier) | C2 − leg, relay DC−, J1 pin 2 | 22 AWG black, Y-spliced near the relay to J1's own 20 AWG lead | Pump ground never goes near the main board |
| P6 | Relay NO screw | J1 pin 1 | 20 AWG red | This is J1's own lead |
| P7 | U3 OUT+ / OUT− | Main board T1 +5V (C2) / GND (C4) | 22 AWG red / black | |
| P8 | Main T2 +5V / GND | S3 breakout 5V / right-hand GND screws | 22 AWG red / black | The S3 gets power here. **Never** through the breakout's barrel jack. T2 also takes the display's VCC / GND (W12). |
| P9 | Main T3 +5V / GND | U4 amp VIN / GND | 22 AWG red / black | T3 GND also takes the lid LED's GND (W11). |

### Signal wires

Numbered W1–W12 so they don't get mixed up with sensors S1/S2 or the S3 board.

| # | From | To | Note |
|---|---|---|---|
| W1 | Main T4 left (C16) | S3 GPIO5 | |
| W2 | Main T4 right (C18) | S3 GPIO6 | |
| W3 | J2 STAND pin 1 / 2 / 3 | T5 +5V (P3) / GND (P7) / OUT (P5) | |
| W4 | J3 BUCKET pin 1 / 2 / 3 | T6 +5V (P21) / GND (P17) / OUT (P19) | |
| W5 | J5 LEAK pin 1 / 2 / 3 | S3 **3V3** / left-hand GND / GPIO7 | 3V3, **not** 5V |
| W6 | R5 100k | One leg under the S3 GPIO7 screw (shared with J5 pin 3), the other under the left-hand GND screw (shared with J5 pin 2). | Sleeve both legs: they cross GPIO5 and 6 |
| W7 | R8 10k, R9 10k | R8: 5V screw → GPIO1 screw. R9: right-hand GND screw → GPIO1 screw. GPIO1 holds one leg of each. | 5V, GND, GPIO1 are the top three right-hand screws. Sleeve the legs. |
| W8 | S3 GPIO4 | Relay IN screw | |
| W9 | S3 GPIO38 / 39 / 40 | Amp BCLK / LRC / DIN | Amp SD and GAIN left empty |
| W10 | Amp green terminal + / − | J4 pin 1 / pin 2 | |
| W11 | Lid T7 GND / LED | Main T3 GND / S3 GPIO15 | Leave a slack loop |
| W12 | DSP1 header | S3 screws, power to main T2 (see [Display header (W12)](#display-header-w12)) | Dupont female on the display, bare end under the screw. Leave a slack loop. |

The slack loops on W11 and W12 let the lid open without pulling on anything.

### Panel connectors (GX12 solder cups)

Solder 15 cm leads to the cups **before** you mount the connector:

1. Slide heat shrink onto the lead.
2. Flux the cup and the wire.
3. Tin both.
4. Join them, then shrink the sleeve over the joint.

| Connector | Pin 1 | Pin 2 | Pin 3 | Note |
|---|---|---|---|---|
| J1 PUMP (2-pin) | +5V_P from relay NO | GND from U2 OUT− | — | **D1 1N4007** across pins 1–2, stripe to pin 1 |
| J5 LEAK | +3V3 | GND | OUT | |
| J2 STAND / J3 BUCKET | +5V | GND | OUT | |
| J4 SPKR | SPK+ | SPK− | — | |

Cable-side plugs:

| Device | Pin 1 | Pin 2 | Pin 3 |
|---|---|---|---|
| CQRobot sensor adapter (J2, J3) | Red (VCC) | Black (GND) | Green (OUT) |
| Pump (J1) | Red | Black | — |
| Leak probe (J5) | VCC | GND | AOUT |

Keep the CQRobot adapter board between the sensor and the plug, with both of its switches **up** (OUT at 5 V when there is water). On the 3V setting, the main board's divider leaves about 2.2 V, too low for the S3 to read reliably. Keep the adapter dry.

---

## Part 6: Before first power

1. **Brick polarity:** confirm which J0 pigtail is + with the meter.
2. **Bucks:** both U2 and U3 read 5.1 V with nothing connected.
3. **Continuity:** both boards pass their beep tests. +5V to GND does not beep anywhere.
4. **First power:** nothing plugged into J1–J5. Plug in 12 V.
5. **Measure:** 5.1 V at main board T1 and at relay DC+.

Then follow step 13, "First power-up", in [assembly.html](assembly.html).

---

## Not known yet

> **Pending: being measured by the builder.** Don't treat these as final.
>
> - **Blue 5.08 mm terminal pins:** whether they fit the perfboard holes.
