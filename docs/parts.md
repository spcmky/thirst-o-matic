# Thirst-O-Matic parts (rev 3.2)

Reference designators (U1, K1, S1, ...) match [the wiring schematic](diagrams/wiring-schematic.svg). If this page and the schematic disagree, the schematic wins.

Most of the build is already on hand. The rest was ordered Dec 12, 2026 (most arrived Dec 14–15). The GX12 kit arrived Dec 17.

## Already owned

### Electronics

| Ref | Part | Notes |
|---|---|---|
| U1 | ESP32-S3 N16R8, Lonely Binary 3-pack with screw-terminal breakout | Powered from +5V into its 5V pin. **Do not** use the breakout's own barrel jack. |
| U2, U3 | MP1584EN buck converters (have 6) | 12 V → 5.1 V. U2 = pump rail, U3 = logic rail. 22 × 17.2 mm (measured Dec 16). Stand ~2.5 mm up on header pieces on the 4×6 cm buck carrier: [bench sheet](buck-carrier/buck-carrier.pdf). |
| U4 | MAX98357A I2S amp (have 6) | On the logic rail. SD and GAIN left unconnected. |
| LS1 | Dayton DMA105-8 4" speaker (have 2) | Goes in the printed speaker box |
| PSU | Facmogu 12 V 3 A brick, 5.5×2.1 mm plug, center positive, UL listed | Plugs into J0 |
| K1 | AEDIKO 1-ch 5 V relay module | Jumper on **H** (GPIO HIGH = pump on) |
| M1 | Submersible pump + vinyl tubing | From last year; replacement ordered (see below) |
| S1 | CQRobot non-contact liquid level sensor #1 | Stuck to the outside of the tree stand |
| — | TC1602A 16x2 parallel LCD | **Not used (spare).** Replaced by the 4.0" touchscreen (DSP1). |
| — | KERWINN barrier strips | |
| — | Arduino Uno R4 WiFi | Spare / bench tool (USB 5 V source for quick pump and sensor tests) |

### From the Arduino Starter Kit

| Ref | Part | Job |
|---|---|---|
| LED1 | 5 mm LED | Status light on the lid |
| SW1 | 6x6 tact button | **Not used (spare).** The touchscreen does everything; reset is the S3's RST button. |
| — | 10k pot | **Not used (spare).** Was the LCD contrast pot (RV1). |
| R1, R3 | 4.7k | Top of the S1 and S2 dividers |
| R2, R4 | 10k | Bottom of the S1 and S2 dividers (5 V sensor output → ~3.4 V). The kit must supply **4× 10k** in total: R2, R4, R8, R9. |
| R5 | 100k | GPIO7 pull-down, at the S3 screw terminal, so an unplugged leak probe reads "leak" |
| R6 | 220 Ω | LED1 series resistor |
| R8, R9 | 10k | 5 V rail monitor divider, at the S3 screw terminal: 5V pin → R8 → GPIO1 → R9 → GND. Not on the perfboard. |
| — | 1k | **Not used (spare).** Was the backlight transistor's base resistor (R7). |
| D1 | 1N4007 | Flyback diode across the pump, at the box end of J1 |
| LK1 | Capacitive soil probe (v1.2 style: VCC, GND, AOUT) | Leak probe on J5, lying flat under the tree stand. Powered from 3V3. This is the same probe the README offers as a bucket sensor stand-in (`reservoir_mode: "capacitive"`). Used as the leak probe, it can't also be the bucket probe. |

**Check your kit first:** R5 (100k) and the soil probe (LK1) may not be in every Starter Kit. Make sure you have both before wiring the leak probe.

### Tools and printer

- Qibaok Qi-28BMA ratchet crimper (26–20 AWG)
- Crimper for insulated spade terminals (speaker quick-disconnects)
- Qibaok JST-XH kit and Qibaok Dupont kit
- Soldering iron, wire strippers, multimeter
- 63/37 (Sn63/Pb37) rosin-core solder, 0.8 mm, 1.8% flux
- Bambu A1. Filament: Bambu PLA Matte, arrived Dec 15 (2× Charcoal, 2× Ivory White, 1× Scarlet Red, 1× Grass Green). Colourway: Grass Green box, Ivory lid, Scarlet accents and speaker box.

## Arrived Dec 14, 2026

| Ref | Part | Used for |
|---|---|---|
| J0 | 5.5×2.1 threaded panel DC jacks with pigtails + caps (6) | 12 V input on the box wall |
| C2, C3 | Xuansn 320-pc electrolytic capacitor kit | C2 = 1000 µF 25 V (pump rail), C3 = 470 µF 25 V (logic rail). Both are in the kit (10 pcs each). C2 is soldered on the buck carrier (4×6 cm perfboard), right across U2's OUT pins, stripe to OUT−. |
| D2 | 1N5822 Schottky diode, 3 A (pack) | Reverse-polarity crowbar across the 12 V input after F1. Stripe to +12 V. If the plug is reversed, D2 holds the input under about 1 V, which protects the bucks. F1 is meant to blow, but may not: a 12 V 3 A supply can go into current limit, or take a long time to blow a 2 A fuse. If nothing powers up, unplug at once, check the plug polarity, then check F1 and D2 before trying again. |
| — | 2N2222A NPN transistors (200) | **Not used (spare).** Was the LCD backlight switch (Q1). The touchscreen has its own. |
| — | Rindion 32-pc double-sided perfboard kit | 5×7 cm main board (dividers). 4×6 cm lid board (LED1). 4×6 cm buck carrier (U2, U3). |
| — | 22 AWG 3-conductor cable | Sensor runs (J2, J3, J5). Its single wires also do the 12 V and 5 V power wiring inside the box. |
| — | 20 AWG 2-conductor cable | Pump (J1) and speaker (J4) runs |
| — | M3 × 4 × 5 heat-set inserts (4 mm long, 5 mm OD), from the insert kit on hand | 20: lid bosses, S3 standoffs, speaker box, speaker baffle (see counts below) |
| — | M2 × 4 × 3.2 heat-set inserts (4 mm long, 3.2 mm OD), from the same insert kit (60 on hand) | 20: relay, main board, U4 amp, buck carrier, display, lid board |
| — | M3 screws, from the M2/M3/M4/M5 socket-head kit on hand | M3 × 6 (8): lid, S3 breakout. M3 × 8 (8): speaker baffle. M3 × 16 (4): speaker grille + driver. |
| — | M2 screws, from the same socket-head kit | M2 × 6 (18): relay, main board, U4 amp, buck carrier, display. M2 × 8 (2): lid board. |
| — | M2 flat washers (8), from the same socket-head kit | Relay (4) and display (4): their holes are 3 mm |
| — | Heat shrink assortment | Every solder joint and cable end |

## Arrived Dec 15, 2026

| Ref | Part | Used for |
|---|---|---|
| DSP1 | Hosyond 4.0" 320x480 TFT, ST7796S (SPI) + FT6336U capacitive touch (I2C 0x38), ~$20.99 | Lid display. Onboard 3.3 V regulator, LVC245 level shifter, backlight transistor, microSD slot (unused). Runs from +5V; backlight ~103 mA. TN panel, best viewed from 12 o'clock (above). |
| F1 | Inline ATC blade fuse holder + 2 A fuses | 12 V input, right after J0. Keep spare 2 A fuses. A reversed plug may or may not blow F1 (see D2). |
| — | 68-pc PCB screw terminal kit (2.54 / 5.08 mm) | Blue 5.08 mm terminals for power wiring. 4 × green 2.54 mm 2-pin on the buck carrier (U2/U3 IN and OUT). |
| — | Flux pen | GX12 solder cups, perfboard |
| M1 (new) | 4-pack DC 3–5 V brushless mini submersible pumps + 2× 1 m vinyl tubing, $10.59 | Replaces last year's pump; spares. 0.18 A, lift 40–110 cm, outlet 7.5 mm OD (fits ~6 mm ID tubing). Calibrate 'Pump flow rate' with the tube going over the bucket rim. |
| LS1 leads | Insulated female quick-disconnects, 2.8 mm + 4.8 mm | Speaker tabs are two sizes (polarity keyed). Crimp onto the 20 AWG speaker cable. Amp end uses the green screw terminal that ships with each MAX98357A. |

## Arrived Dec 17, 2026

| Ref | Part | Used for |
|---|---|---|
| J1–J5 | GX12 (M12 thread) aviation connector kit with 2-pin and 3-pin pairs. Each pair is a panel-mount female socket + a male cable plug. Need at least 3× 2-pin pairs and 3× 3-pin pairs. | Panel connectors: 2-pin J1 (pump), J4 (speaker, plus a 2nd pair for the speaker box end); 3-pin J2, J3, J5. Not GX16: the box holes are sized for 12 mm threads. Pin counts in the kit are not confirmed yet. |

## Still on order

| Ref | Part | Used for |
|---|---|---|
| S2 | CQRobot non-contact level sensor #2 (ASIN B07ZMHJ6NN) | Bucket empty/water (on/off only), stuck to the outside of the bucket. Drives the REFILL BUCKET alert and the bucket gauge's empty and refill detection. |

## Still to buy

| Ref | Part | Used for |
|---|---|---|
| — | 3 mm round closed-cell foam (sponge) cord, 1 m | Seal between the speaker box and baffle. Lies in the groove in the box rim: about 47 cm all round, ends butted together. |
| — | Polyester pillow stuffing (polyfill), small bag | Loose fill behind the speaker driver, so the wires can't rattle. The box holds about 2 litres. |

## Connectors at a glance

All panel connectors sit on the box's bottom wall, 30 mm apart. Left to right: J1, J5, J2, J3, J4, J0.

| Ref | Label | Type | Pinout |
|---|---|---|---|
| J1 | PUMP | GX12 2-pin | 1 +5V_P (switched), 2 GND |
| J5 | LEAK | GX12 3-pin | 1 +3V3, 2 GND, 3 OUT |
| J2 | STAND | GX12 3-pin | 1 +5V, 2 GND, 3 OUT |
| J3 | BUCKET | GX12 3-pin | 1 +5V, 2 GND, 3 OUT |
| J4 | SPKR | GX12 2-pin | 1 SPK+, 2 SPK− |
| J0 | 12V | 5.5×2.1 panel DC jack | Center + |

Inside the box:

- **JST-XH** (crimped) for signal wires
- **Dupont** to the S3, and to the touchscreen's 14-pin 2.54 mm header (so the lid unplugs)
- **Blue 5.08 mm screw terminals** for power. The buck carrier uses green 2.54 mm terminals instead: fine here (pump 0.18 A, whole input under 1 A). Use 22 AWG with tinned ends.

Each CQRobot sensor plugs into its own small adapter board. The lead leaving the adapter is red = VCC (+5V), black = GND, green = OUT. Set both adapter switches up: OUT is then 5 V when there is water.

## Screw and insert counts

Counted from `enclosure/enclosure.py` with `use_inserts = True`. Every screw goes into a heat-set insert.

| Where | Count | Insert and screw |
|---|---|---|
| Box lid bosses | 4 | M3 insert, M3 × 6 |
| S3 breakout standoffs | 4 | M3 insert, M3 × 6 + M3 washer (its holes are 4.8 mm) |
| Speaker box rim: 4 corners + the middle of each side (hold the baffle) | 8 | M3 insert, M3 × 8 |
| Relay standoffs | 4 | M2 insert, M2 × 6 + M2 washer (its holes are 3 mm) |
| 5×7 main board standoffs | 4 | M2 insert, M2 × 6 |
| U4 amp standoffs | 2 | M2 insert, M2 × 6 |
| Buck carrier standoffs | 4 | M2 insert, M2 × 6 |
| Display posts (4.0" module) | 4 | M2 insert, M2 × 6 + M2 washer (its holes are 3 mm). Holes are 5.5 mm deep: a longer screw bottoms out before it clamps. An M3 insert is too wide beside the glass. |
| Lid board posts (diagonal corners) | 2 | M2 insert, M2 × 8 |
| Speaker baffle (holds grille + driver) | 4 | M3 insert pressed in from the **back** of the baffle, M3 × 16. Heads sit in 3.5 mm deep grille recesses. |

Totals (every size and length is also in the hardware table in [assembly.html](assembly/assembly.html)):

- **Inserts:** 20 × M3 (M3 × 4 × 5), 20 × M2 (M2 × 4 × 3.2)
- **Screws:** M3 × 6 (8), M3 × 8 (8), M3 × 16 (4), M2 × 6 (18), M2 × 8 (2)
- **Washers:** M2 (8: relay, display), M3 (4: S3 breakout)

**Posts:** standoffs and lid posts flare out 1.8 mm at the foot (`base_r`), so they resist snapping off. Standoffs closer than 14.5 mm are joined by a 3 mm high wall. That leaves 3 mm under each board in the box, so trim solder leads to under 3 mm.

If you don't want inserts, set `use_inserts = False`. The holes then shrink to pilots for screws driven straight into the PLA: 3.0 mm for M3, 1.9 mm for M2. The display then takes M3 × 6 instead of M2 × 6.

## Measure before printing

### Still to measure

These are marked `MEASURE` in `enclosure/enclosure.py`, or still need a fit check. Check each one, edit `Params`, and rebuild. A wrong number here means a part that doesn't fit, and a reprint of a large box.

| What to measure | `Params` field(s) | Current value |
|---|---|---|
| Pump tube outer diameter | `tube_od` | 8 mm |
| Lid board 0.1" grid centred on the board | `lid_board` | Assumed centred. Sets where LED1 lands. |
| Stand lip thickness at the anchor hole | `stand_lip_t` | 3.0 mm. Only used by the optional `tube_anchor`. |
| Eye bolt shaft diameter (tube strap) | — (not in the model) | — |
| Tube path length | — (not in the model) | — |
| Speaker box joint: tongue in groove, on the `fit_test_joint` coupon | `spk_groove_w` | 3.2 mm |

The first two coupons are done (PLA Matte), so the box and lid are ready to print. The third comes before the speaker box and baffle:

- **`fit_test`:** GX12, DC jack and LED holes (LED 5.0 / 5.2 / 5.4). Printed Dec 17. Best fits: GX12 12.2 mm, DC jack 11.8 mm, LED 5.4 mm.
- **`fit_test_screws`:** M2 inserts only (2.8 / 2.9 / 3.0 / 3.1). Printed Dec 18. Best fit: 3.0 mm in both post shapes. The posts match the thinnest real ones, so a post that cracks here would crack in the real part.
  - **M2 BOARD:** amp standoff shape.
  - **M2 SCREEN:** display post shape. Its flat side leaves a 0.9 mm wall at 3.0 mm.
- **`fit_test_joint`:** one 45 mm corner of the speaker box rim and baffle. **Not printed yet** (41 min, 18 g).
  - Melt in one M3 insert, lay a bit of foam cord in the groove, and screw the two halves together with one M3 × 8.
  - The faces must close fully, with no gap. Too tight or too loose? Change `spk_groove_w` and rebuild.

### Already measured (for reference)

The lid has a 4.0" window, a 1 mm glass recess, and four posts for DSP1. DSP1 was measured Dec 15 and 16.

| What was measured | `Params` field(s) | Current value |
|---|---|---|
| DSP1 PCB outline | `lcd_pcb` | 108 × 60.1 mm (measured) |
| DSP1 M3 hole spacing | `lcd_holes` | 101 × 54.6 mm centre to centre (measured, 3 mm holes) |
| DSP1 glass + touch panel outline | `lcd_bezel` | 95 × 60.1 mm (measured; height same as the PCB) |
| DSP1 PCB front to glass front | `lcd_bezel_h` | 5.3 mm (measured). Header/parts stick out 10 mm behind the PCB. |
| DSP1 glass offset from PCB centre (away from the header) | `lcd_win_dx` | −0.3 mm (measured: gaps L 6.4, R 7.0) |
| S3 terminal board outline + hole inset | `esp_board` | 72×56 mm, holes 4.8 mm, 1.4 mm from the edges (centres 3.8 mm in): measured Dec 16 |
| Dayton basket diameter just under the frame (cutout) | `spk_cutout_d` | 98.5 mm hole for a 96.8 mm basket; 97.5 mm printed too tight on Dec 19 and caught the top of the basket (frame 104 mm square, holes 90.5 mm square, basket 38 mm deep: measured) |
| GX12 socket | `gx12_hole` | 12.2 mm hole, 11.0 mm across flats, for an 11.7 mm thread, 10.7 mm across its two flats (thread 9 mm long, flange 15 mm, nut 16.78 mm corner to corner, 13.6 mm from back of flange to solder cup tips: measured Dec 17). The 12.2 mm hole was confirmed on the `fit_test` coupon (Dec 17, PLA Matte). |
| DC jack thread | `dc_hole` | 11.8 mm hole, 10.6 mm across flats, for an 11.5 mm thread, 10.5 mm across its two flats (measured Dec 17). Hole picked with the `fit_test` coupon (Dec 17, PLA Matte). |
| Status LED hole | `led_d` | 5.4 mm. Fits the 5 mm LED (`fit_test`, Dec 17, PLA Matte). |
| M3 heat-set insert hole | `insert_d` | 4.6 mm. M3 × 4 × 5 inserts melted into 4.2 / 4.4 / 4.6 / 4.8; 4.6 looked best (Dec 17, PLA Matte). |
| M2 heat-set insert hole | `m2_insert_d` | 3.0 mm. M2 × 4 × 3.2 inserts melted into 2.8 / 2.9 / 3.0 / 3.1; 3.0 best in both the board and screen post shapes (Dec 18, PLA Matte). |
| M2 screw straight into plastic | `m2_pilot` | 1.9 mm. The screw held (Dec 17, PLA Matte). Only used with `use_inserts = False`. |
| M3 screw straight into plastic | `self_tap_d` | 3.0 mm, tested in a thin 4 mm post (Dec 17, PLA Matte). Not tried in the new 7 mm display post. Only used with `use_inserts = False`. |

## Build tips

### Soldering

- **Tin both sides first.** Tin the wire and the pad (or solder cup), then join them. The joint takes a second instead of ten.
- **Flux the GX12 solder cups.** A dab from the flux pen makes solder flow into the cup instead of balling up on top.
- **Slide heat shrink on before you solder.** You can't add it after the connector is on.

### Crimping (JST-XH and Dupont)

- Strip **2–2.5 mm**. Longer and bare wire sticks out past the contact; shorter and the crimp grabs insulation.
- If a crimp goes wrong, use the crimper's **ratchet release** lever to open the jaws. Don't force it.
- **Tug-test every crimp.** A firm pull should not move the wire. Redo it if it does.

### Parts that only go in one way

- **Electrolytic caps:** the stripe marks the **negative** leg. Backwards caps on a 12 V or 5 V rail can fail hard.

### Before the first power-up

1. **Check the brick.** Put the multimeter on the plug: center pin should read **+12 V**.
2. **Check the DC jack pigtails.** Pigtail colors are not a promise. Plug the brick in and confirm which wire is + before landing it on F1.
3. **Set both MP1584s to 5.1 V** with nothing connected to their outputs. Turn the trim pot, measure, repeat. You can't trust the factory pot setting, and too high a voltage would damage the S3.
4. Only then connect U2 to the relay and pump, and U3 to the logic side.
