# Thirst-O-Matic (rev 3.2)

**Thirst-O-Matic** is a Christmas tree watering controller. It keeps the tree stand topped up without anyone touching it for days. A non-contact sensor on the stand detects a low level, and a pump refills the stand from an orange Home Depot 5-gal bucket.

- **Controller:** ESP32-S3 running ESPHome, in a printed box behind the tree
- **Power:** mains only (12 V brick). No battery.
- **Control and alerts:** Home Assistant on a Beelink mini PC, plus the HA phone app
- **Safety:** all checks run on the ESP32, so a Wi-Fi or HA outage never disables them

![System overview](docs/diagrams/system-overview.svg)

## What changed since last year (2025)

| Change | Why |
|---|---|
| **Two isolated 5 V rails** from one 12 V brick | Last year the pump sagged the shared supply and confused the relay. Now the pump has its own converter. |
| **4.0" touchscreen** on the lid | Levels, today's watering, and Wi-Fi/HA status at a glance, plus on-screen controls, without opening the app. Replaces the 16x2 LCD. |
| **2nd CQRobot sensor** on the bucket | Raises a REFILL BUCKET alert and pauses the pump before it runs dry |
| **Estimated bucket gauge** | Shows bucket % and litres left on the touchscreen and in HA. Detects refills and calibrates itself. |
| **GX12 panel connectors** | Locking, keyed plugs. Cables can't be swapped or pulled loose by accident. |
| **Separate speaker box** | Hardware for a voice feature (firmware is in progress on another branch) |
| **No piezo** | Alerts go to the phone and the touchscreen instead. No local beeps. |
| **New name: Thirst-O-Matic** | On the lid, the touchscreen splash, and HA entity names. Hostname stays `tree-watering`, so HA keeps the device. |

## Architecture

### Power

![Wiring schematic](docs/diagrams/wiring-schematic.svg)

```text
12 V brick → J0 → F1 (2 A) ─┬─ U2 MP1584 → +5V_P  (pump rail: relay, pump, D1, C2 1000 µF)
                            └─ U3 MP1584 → +5V    (logic rail: ESP32-S3, sensors, touchscreen, amp, C3 470 µF)
```

- Both bucks are set to **5.1 V**.
- **Star ground:** grounds join only at J0. Pump current never flows through the logic ground wires.
- **D1 (1N4007)** across the pump soaks up the voltage spike when the motor turns off.
- The S3 is fed from +5V into its 5V pin. **Do not** power it through its breakout board's own barrel jack.

### Sensors

- **S1 (stand)** and **S2 (bucket)** are CQRobot non-contact sensors stuck to the *outside* of each container. Nothing electrical sits in the water.
- They output 5 V, so each goes through a **4.7k/10k divider** to bring the signal down to ~3.4 V for the S3.
- S2 is read through the ADC. That lets the kit soil probe stand in on the same J3 pins (`reservoir_mode: "capacitive"`), hung in the bucket by the printed `probe_hanger`.
- An unplugged S2 reads as "bucket empty", so a loose cable stops the pump instead of running it dry.
- S2 only says "water" or "empty". The bucket % comes from the [bucket gauge](#bucket-gauge).

### Display and panel

- **Hosyond 4.0" 320x480 TFT** (DSP1): ST7796S display driver on SPI, FT6336U capacitive touch on I2C (0x38).
- The module has its own 3.3 V regulator, LVC245 level shifter, and backlight transistor. No contrast pot, transistor, or level-shifter chip is needed.
- **Power:** +5V logic rail. The backlight draws ~103 mA.
- **Backlight:** PWM-dimmed on GPIO14. It shows up in HA as a dimmable light.
- **TN panel:** best viewing angle is 12 o'clock (from above), which suits a box sitting low behind the tree.
- The microSD slot is not used.
- **Firmware:** ESPHome LVGL, landscape 480x320. Needs PSRAM (octal), which is enabled in the config. The UI refreshes every 500 ms.

**Screens:**

- **Boot splash:** "THIRST-O-MATIC" for 4 s, then three tabs along the bottom.

| Tab | Shows |
|---|---|
| **Water** | Tall bucket gauge bar (blue > 25%, amber ≤ 25%, red ≤ 10%), big %, litres left (`EMPTY - refill me!` when S2 reads empty). Tree stand card (green FULL / amber LOW). Controller state (`Watering...` while pumping). `Today: N mL in N runs`. |
| **Controls** | Bucket filled, Prime pump, Auto watering switch (synced with HA), Clear lockout (long-press), Brightness slider |
| **Status** | Wi-Fi state and dBm, uptime, total water, firmware v3.2 |

- **Alert overlay:** red **LOCKED OUT** shows the fault text (long-press **Hold to clear**). Amber **BUCKET EMPTY** has a long-press button that marks the bucket filled. Either alert forces full brightness.
- **Dimming:** drops to 15% after 2 min idle, unless an alert is showing. Any touch restores full brightness.
- **Button:** tap = next tab (and full brightness). Hold 3 s = clear the lockout if locked out, otherwise mark the bucket filled.

**First power-up tuning** (in `esphome/tree-watering.yaml`):

- Colours look inverted → flip `invert_colors`.
- Red and blue swapped → flip `color_order`.
- Touches land in the wrong place → adjust the touchscreen `transform`.

- **Status LED** (5 mm, 220 Ω):

| State | LED |
|---|---|
| OK | Short blink every 3 s |
| Pumping | Solid |
| Bucket low | Slow blink (1 s) |
| Lockout | Fast blink (250 ms) |

### Bucket gauge

The bucket CQRobot is on/off only, so the level is an **estimate**: pump run time × **Pump flow rate** since the last fill. Logic is the `BucketGauge` struct in `esphome/tree_watering.h`.

- **Mark a fill:** press **Bucket filled** in HA, or hold the panel button 3 s (when not locked out). The gauge goes to 100%.
- **Refill auto-detect:** after S2 has read empty, it must read water for **60 s straight** to count as a refill. Brief slosh is ignored.
- **Self-calibration:** after a known fill (button, HA, or auto-detect), the next time the bucket runs empty the measured usage becomes the new **Bucket usable volume**. It's only accepted if it's 0.25–4× the current value. This also absorbs flow-rate error.
- **Display rules:** 0% when S2 reads empty. Never below 1% while S2 still sees water.
- Gauge state survives a reboot.

**Calibration tip:** set **Pump flow rate** once by timing the pump into a measuring cup. Set **Bucket usable volume** roughly (the water above the bucket sensor). It corrects itself after the first fill-to-empty cycle.

### Audio

MAX98357A I2S amp (U4) on GPIO 38/39/40 drives a Dayton DMA105-8 in its own printed box through J4. The hardware is in place now; the voice feature is still being built on another branch.

### Pin map

GPIO35–37 are left alone. On the N16R8 they're wired to the octal PSRAM.

| GPIO | Function | Notes |
|---|---|---|
| 4 | Pump relay IN | HIGH = pump on. Low at boot/reset, so the pump starts off. |
| 5 | Stand sensor S1 | Through R1/R2 divider |
| 6 | Bucket sensor S2 | ADC, through R3/R4 divider |
| 8 | TFT LCD_RST | |
| 9 | TFT LCD_RS (DC) | |
| 10 | TFT LCD_CS | |
| 11 | TFT SDI (MOSI) | SPI |
| 12 | TFT SCK | SPI |
| 14 | TFT LED (backlight) | PWM dimming. Module has its own backlight transistor. |
| 15 | Status LED | Via R6 220 Ω |
| 16 | Panel button | To GND, internal pull-up |
| 17 | Touch CTP_SDA | I2C, FT6336U at 0x38 |
| 18 | Touch CTP_SCL | I2C |
| 21 | Touch CTP_RST | |
| 38, 39, 40 | I2S BCLK, LRC, DIN | MAX98357A |

### Connectors

All panel connectors are on the bottom wall of the box, so water can't run in along a cable. Left to right:

| Ref | Label | Type | Pinout |
|---|---|---|---|
| J1 | PUMP | GX12 2-pin | 1 +5V_P (switched), 2 GND |
| J3 | BUCKET | GX12 3-pin | 1 +5V, 2 GND, 3 OUT |
| J2 | STAND | GX12 3-pin | 1 +5V, 2 GND, 3 OUT |
| J4 | SPKR | GX12 2-pin | 1 SPK+, 2 SPK− |
| J0 | 12V | 5.5×2.1 panel DC jack | Center + |

Inside the box: crimped JST-XH for signals, Dupont to the S3, and blue 5.08 mm screw terminals for power.

**Touchscreen wiring** uses the module's 14-pin 2.54 mm header with Dupont leads, so the lid unplugs.

| Module pin | Connects to |
|---|---|
| VCC | +5V |
| GND | GND |
| LCD_CS | GPIO10 |
| LCD_RST | GPIO8 |
| LCD_RS (DC) | GPIO9 |
| SDI (MOSI) | GPIO11 |
| SCK | GPIO12 |
| LED | GPIO14 |
| CTP_SCL | GPIO18 |
| CTP_SDA | GPIO17 |
| CTP_RST | GPIO21 |
| SDO, CTP_INT, SD_CS | Not connected |

### Safety behaviour

Logic lives in `esphome/tree_watering.h` and is unit tested in `test/`.

| Rule | Default | Effect |
|---|---|---|
| Debounce | 3 s | A level reading must hold this long before it counts |
| Max single run | 5 s | Pump stops at the limit, or right away when the stand reads full |
| Settle time | 30 s | Wait after each run before checking the level again |
| No-progress limit | 4 runs | That many runs in a row without the stand reaching full → **lockout** |
| Hourly cap | 60 s pump time | Reached → **lockout** |
| Daily cap | 300 s pump time | Reached → **lockout** |
| Bucket low | — | Pump held off, and a running pump stops. Clears by itself once S2 reads water again. |

- **Lockouts survive a reboot.** The fault code is saved to flash.
- **Clear a lockout:** press **Clear lockout** in HA, or hold the panel button for 3 s while locked out. This also resets the hourly/daily counters.
- **Boot state:** the controller assumes the stand is full until a debounced reading says otherwise.
- All defaults except debounce are editable in HA and stored on the device.

## Quick start

### 1. Firmware

Needs the ESPHome CLI.

1. Create the secrets file, then fill in Wi-Fi, the fallback AP password, and an API key (`openssl rand -base64 32`).

   ```bash
   cp esphome/secrets.yaml.example esphome/secrets.yaml
   ```

2. Compile to check the config:

   ```bash
   esphome compile esphome/tree-watering.yaml
   ```

3. Flash. The first flash goes over USB; after that, updates go over the air.

   ```bash
   esphome run esphome/tree-watering.yaml
   ```

If the device can't join Wi-Fi, it starts a fallback AP named `Tree-Watering Setup` with a captive portal.

### 2. Host tests

Unit tests for the safety controller. Needs `g++` with C++17.

```bash
bash test/run.sh
```

### 3. Diagrams

Regenerates `docs/diagrams/*.svg` from `docs/diagrams/build_diagrams.py`. Edit the script, not the SVGs.

```bash
python3 docs/diagrams/build_diagrams.py
```

### 4. Enclosure

Needs [uv](https://docs.astral.sh/uv/). The script installs build123d and renders previews.

```bash
./enclosure/build.sh
```

Outputs:

- `enclosure/out/*.stl`, `*.3mf`: printable parts. Send the 3MF files to Bambu Studio.
- `enclosure/out/controller.step`, `speaker.step`: assemblies. Open them in FreeCAD to inspect.
- `enclosure/previews/*.png`: rendered previews

Measure the `MEASURE` sizes before printing. See [docs/parts.md](docs/parts.md#measure-before-printing).

## Firmware settings

Set these substitutions at the top of `esphome/tree-watering.yaml`.

| Substitution | Default | Meaning |
|---|---|---|
| `pump_active_low` | `"false"` | AEDIKO relay with its jumper on H. Use `"true"` for last year's active-low Songle relay. |
| `stand_inverted` | `"false"` | `"false"` = GPIO5 reads HIGH with water. If you set the CQRobot MODE so OUT goes LOW with water, use `"true"`. A cut cable then reads "full" and the pump stays off. |
| `reservoir_installed` | `"true"` | `"false"` if no bucket sensor is fitted. The no-progress lockout still catches an empty bucket. |
| `reservoir_mode` | `"cqrobot"` | `"cqrobot"` (2nd CQRobot on the bucket) or `"capacitive"` (soil probe in the bucket) |
| `reservoir_wet_v` / `reservoir_dry_v` | `"1.0"` / `"1.4"` | Capacitive mode only. Read **Bucket sensor** in HA with the probe in water and in air. Set wet just above the wet reading and dry just below the dry reading. |

## Home Assistant entities

The ESPHome `friendly_name` is **Thirst-O-Matic**, so HA prefixes entity names with it (e.g. "Thirst-O-Matic Bucket level").

| Type | Entities |
|---|---|
| Binary sensors | Pump running, Stand water, Reservoir empty, Locked out |
| Text sensors | State, Lockout reason |
| Sensors | Bucket level (%), Bucket remaining (L), Runs today, Water delivered today (mL), Water delivered total (L), Last run duration, Last watered, Wi-Fi signal, Uptime |
| Diagnostic sensors | Bucket sensor (V), Runs without progress |
| Light | Display backlight (dimmable) |
| Switch | Auto watering |
| Buttons | Clear lockout, Bucket filled, Prime pump (3 s run, ignores the stand sensor), Restart, Safe mode boot |
| Config numbers | Max pump run, Settle time, Max runs without progress, Hourly pump cap, Daily pump cap, Pump flow rate (mL/s), Bucket usable volume (L, default 15, range 1–25) |

Water volumes and the bucket gauge are estimates: pump run time × **Pump flow rate** (default 20 mL/s). Time a real fill and set the flow rate for better numbers.

## Enclosure

`enclosure/enclosure.py` (build123d) is the master copy. Change sizes in its `Params` class, never in the exported files.

![Enclosure assembly](enclosure/previews/assembly.png)

- **Controller box:** 195 × 135 × 58 mm body, 223 mm wide across the mounting ears. Lid adds 3.5 mm.
- **Speaker box:** 140 × 140 × 120 mm.
- **Printer:** Bambu A1, PLA Basic black, 0.4 mm nozzle, 0.2 mm layers, 4 walls, 25% gyroid.
- **Screws:** M3 heat-set inserts (`use_inserts = True`). Set it to `False` to drive M3 screws straight into the plastic.

| Part | Purpose |
|---|---|
| `box` | Base: standoffs, module bays, GX12 holes on the bottom wall, zip-tie anchors, weep hole, mounting ears. Back engraved "THIRST-O-MATIC v3.2". |
| `lid` | Display window, LED and button, posts for the display and lid board. Engraved "THIRST-O-MATIC". **Still has the 16x2 LCD cutout.** The 4.0" window and mount are pending until the module arrives and is measured. |
| `gasket` | Optional lid seal (TPU) |
| `button_cap` | Plunger for the 6x6 tact switch |
| `module_clamp` | Holds boards with no mounting holes (MP1584s, amp). Print 6. |
| `speaker_box` | Sealed box for the Dayton driver, GX12 socket in the back |
| `speaker_baffle` | Front panel the driver screws into |
| `speaker_grille` | Guard over the cone, held by the driver screws |
| `tube_clip` | Holds the pump tube on the stand rim |
| `probe_hanger` | Hangs the soil probe in the bucket (capacitive mode only) |

Previews:

| | |
|---|---|
| ![Box connectors](enclosure/previews/box-connectors.png) | ![Box interior](enclosure/previews/box-interior.png) |
| ![Lid front](enclosure/previews/lid-front.png) | ![Lid underside](enclosure/previews/lid-underside.png) |
| ![Speaker box](enclosure/previews/speaker.png) | ![Tube clip](enclosure/previews/tube-clip.png) |

## Repo layout

| Path | Contents |
|---|---|
| `esphome/tree-watering.yaml` | ESPHome config: pins, entities, display, control loop |
| `esphome/tree_watering.h` | Safety controller and bucket gauge (plain C++, shared with the tests) |
| `esphome/secrets.yaml.example` | Template for `secrets.yaml` (git-ignored) |
| `test/` | Host unit tests for the controller |
| `enclosure/` | build123d model, build script, previews |
| `docs/parts.md` | Bill of materials, measurements, build tips |
| `docs/diagrams/` | Diagram generator and SVG output |
| `legacy/arduino/` | Last year's Arduino UNO sketch and its tests |

Full parts list and build tips: [docs/parts.md](docs/parts.md).
