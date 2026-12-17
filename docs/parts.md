# Thirst-O-Matic parts (rev 3.2)

Reference designators (U1, K1, S1, ...) match [the wiring schematic](diagrams/wiring-schematic.svg). If this page and the schematic disagree, the schematic wins.

Most of the build is already on hand. The rest was ordered Dec 12, 2026 (most arrived Dec 14–15). The GX12 kit was ordered Dec 15, due Dec 17.

## Already owned

### Electronics

| Ref | Part | Notes |
|---|---|---|
| U1 | ESP32-S3 N16R8, Lonely Binary 3-pack with screw-terminal breakout | Powered from +5V into its 5V pin. **Do not** use the breakout's own barrel jack. |
| U2, U3 | MP1584EN buck converters (have 6) | 12 V → 5.1 V. U2 = pump rail, U3 = logic rail. |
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
| SW1 | 6x6 tact button | Tap = next tab. Hold 3 s = clear lockout, or mark the bucket filled if not locked out. |
| — | 10k pot | **Not used (spare).** Was the LCD contrast pot (RV1). |
| R1, R3 | 4.7k | Top of the S1 and S2 dividers |
| R2, R4 | 10k | Bottom of the S1 and S2 dividers (5 V sensor output → ~3.4 V). The kit must supply **4× 10k** in total: R2, R4, R8, R9. |
| R5 | 100k | GPIO7 pull-down, at the S3 screw terminal, so an unplugged leak probe reads "leak" |
| R6 | 220 Ω | LED1 series resistor |
| R8, R9 | 10k | 5 V rail monitor divider, at the S3 screw terminal: 5V pin → R8 → GPIO1 → R9 → GND. Not on the perfboard. |
| — | 1k | **Not used (spare).** Was the backlight transistor's base resistor (R7). |
| D1 | 1N4007 | Flyback diode across the pump, at the box end of J1 |
| LK1 | Capacitive soil probe (v1.2 style: VCC, GND, AOUT) | Leak probe on J5, lying flat under the tree stand. Powered from 3V3. This is the same probe the README offers as a bucket sensor stand-in (`reservoir_mode: "capacitive"`). Used as the leak probe, it can't also be the bucket probe. |

### Tools and printer

- Qibaok Qi-28BMA ratchet crimper (26–20 AWG)
- Qibaok JST-XH kit and Qibaok Dupont kit
- Soldering iron, wire strippers, multimeter
- 63/37 (Sn63/Pb37) rosin-core solder, 0.8 mm, 1.8% flux
- Bambu A1. Filament: Bambu PLA Matte ordered direct from Bambu (2× Charcoal, 2× Ivory White, 1× Scarlet Red, 1× Grass Green; 3–6 day processing). Colourway: Grass Green box, Ivory lid, Scarlet accents and speaker box.

## Arrived Dec 14, 2026

| Ref | Part | Used for |
|---|---|---|
| J0 | 5.5×2.1 threaded panel DC jacks with pigtails + caps (6) | 12 V input on the box wall |
| C2, C3 | Xuansn 320-pc electrolytic capacitor kit | C2 = 1000 µF 25 V (pump rail), C3 = 470 µF 25 V (logic rail). Both are in the kit (10 pcs each). |
| D2 | 1N5822 Schottky diode, 3 A (pack) | Reverse-polarity crowbar across the 12 V input after F1. Stripe to +12 V. A reversed plug blows F1 instead of the bucks. |
| — | 2N2222A NPN transistors (200) | **Not used (spare).** Was the LCD backlight switch (Q1). The touchscreen has its own. |
| — | Rindion 32-pc double-sided perfboard kit | 5×7 cm main board (dividers). 4×6 cm lid board (LED1, SW1). |
| — | 22 AWG 3-conductor cable | Sensor runs (J2, J3, J5) |
| — | 20 AWG 2-conductor cable | Pump (J1) and speaker (J4) runs |
| — | M3 heat-set inserts | Box, standoffs, speaker box (see counts below) |
| — | M3 screws | Lid, boards, module clamps, driver |
| — | M2.5 × 6 screws (2) | U4 amp onto its 2 standoffs, straight into plastic. Check the amp's hole size first: if the holes are 3.2 mm or larger, M3 works. |
| — | Heat shrink assortment | Every solder joint and cable end |

## Arrived Dec 15, 2026

| Ref | Part | Used for |
|---|---|---|
| DSP1 | Hosyond 4.0" 320x480 TFT, ST7796S (SPI) + FT6336U capacitive touch (I2C 0x38), ~$20.99 | Lid display. Onboard 3.3 V regulator, LVC245 level shifter, backlight transistor, microSD slot (unused). Runs from +5V; backlight ~103 mA. TN panel, best viewed from 12 o'clock (above). |
| F1 | Inline ATC blade fuse holder + 2 A fuses | 12 V input, right after J0. Keep spare 2 A fuses (D2 blows F1 if the plug is reversed). |
| — | 68-pc PCB screw terminal kit (2.54 / 5.08 mm) | Blue 5.08 mm terminals for power wiring. |
| — | Flux pen | GX12 solder cups, perfboard |
| M1 (new) | 4-pack DC 3–5 V brushless mini submersible pumps + 2× 1 m vinyl tubing, $10.59 | Replaces last year's pump; spares. 0.18 A, lift 40–110 cm, outlet 7.5 mm OD (fits ~6 mm ID tubing). Calibrate 'Pump flow rate' with the tube going over the bucket rim. |
| LS1 leads | Insulated female quick-disconnects, 2.8 mm + 4.8 mm | Speaker tabs are two sizes (polarity keyed). Crimp onto 18–22 AWG speaker cable. Amp end uses the green screw terminal that ships with each MAX98357A. |

## Still on order

| Ref | Part | Used for |
|---|---|---|
| J1–J5 | GX12 (M12 thread) aviation connector kit with 2-pin and 3-pin pairs. Each pair is a panel-mount female socket + a male cable plug. Need at least 3× 2-pin pairs and 3× 3-pin pairs. A common "2–6 pin, 5 pairs each" kit covers it. | Panel connectors: 2-pin J1 (pump), J4 (speaker, plus a 2nd pair for the speaker box end); 3-pin J2, J3, J5. Not GX16: the box holes are sized for 12 mm threads. Ordered Dec 15, due Thu Dec 17. |
| S2 | CQRobot non-contact level sensor #2 (ASIN B07ZMHJ6NN) | Bucket empty/water (on/off only), stuck to the outside of the bucket. Drives the REFILL BUCKET alert and the bucket gauge's empty and refill detection. |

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
- **Blue 5.08 mm screw terminals** for power

The CQRobot leads are brown = +5V, yellow = OUT, blue = GND.

## Screw and insert counts

Counted from `enclosure/enclosure.py` with `use_inserts = True`.

| Where | Count | Hole type |
|---|---|---|
| Box lid bosses | 4 | Heat-set insert |
| Board standoffs (S3, relay, 5×7 perfboard) | 12 | Heat-set insert |
| Speaker box baffle bosses | 4 | Heat-set insert |
| Module clamps (U2, U3) | 4 | M3 straight into plastic |
| U4 amp standoffs | 2 | M2.5 straight into plastic |
| LCD posts (4.0" module) | 4 | M3 straight into plastic |
| Lid board posts | 2 | M3 straight into plastic |
| Speaker driver | 4 | M3 straight into plastic |

That is **20 inserts**. Screw lengths are not set in the model; pick them to fit once parts are in hand.

If you don't want inserts, set `use_inserts = False`. The insert holes then shrink to 2.6 mm pilots for M3 screws driven straight into the PLA.

## Measure before printing

**Lid display sizes are mostly measured.** The lid has a 4.0" window, a 1 mm glass recess, and four posts for DSP1. DSP1 was measured Dec 15. Still guesses: PCB height (`lcd_pcb`), horizontal hole spacing (`lcd_holes`) and glass height (`lcd_bezel`). Measure those before printing the lid.

These sizes are marked `MEASURE` in `enclosure/enclosure.py`. Check each with calipers, edit `Params`, and rebuild. A wrong number here means a part that doesn't fit, and a reprint of a large box.

| What to measure | `Params` field(s) | Current value |
|---|---|---|
| DSP1 PCB outline | `lcd_pcb` | W 108 mm (measured); H 62 still a guess |
| DSP1 M3 hole spacing | `lcd_holes` | Y 54.6 mm (measured, 3 mm holes); X 101 still a guess |
| DSP1 glass + touch panel outline | `lcd_bezel` | W 95 mm (measured); H 62 still a guess |
| DSP1 PCB front to glass front | `lcd_bezel_h` | 5.3 mm (measured). Header/parts stick out 10 mm behind the PCB. |
| DSP1 glass offset from PCB centre (away from the header) | `lcd_win_dx` | −0.3 mm (measured: gaps L 6.4, R 7.0) |
| S3 terminal board outline + hole inset | `esp_board` | 72×56 mm, holes 4.8 mm, 1.4 mm from the edges (centres 3.8 mm in): measured Dec 16 |
| AEDIKO relay outline + hole inset | `relay` | 50×26 mm, 3.0 mm |
| MP1584 outline (U2, U3) | `modules` | 22.5×17.5 mm |
| MAX98357A outline (U4) | `amp_board` | 18.5×19.5 mm outline, hole centres 2.5 mm in from the terminal-edge corners, ~2.5 mm holes (`amp_screw_pilot` sized for M2.5) |
| DC jack thread | `connectors` ("12V") | 11.2 mm hole |
| GX12 socket fit | `connectors` | 12.2 mm hole |
| Dayton basket diameter just under the frame (cutout) | `spk_cutout_d` | 97.5 mm hole for a 96.8 mm basket (frame 104 mm square, holes 90.5 mm square, basket 38 mm deep: measured) |
| Pump tube outer diameter | `tube_od` | 8 mm |
| 5×7 perfboard hole spacing | `aux_board` | 70×50 mm, 2.5 mm inset |
| 4×6 lid board hole spacing | `panel_posts` | 30 mm apart |
| Stand lip / eye bolt shaft diameter (tube strap) | — (not in the model) | — |
| Tube path length | — (not in the model) | — |
| Tact switch height | `panel_post_h` | 8 mm posts. `button_cap` assumes the stem tip is ~5 mm above the board. |

A cheap way to check a fit: print one connector hole or one standoff pair as a test piece before printing the full box.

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
