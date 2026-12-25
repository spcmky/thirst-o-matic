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
| **Tree drinking history** | 30 days of daily water, season total, and daily average, on the touchscreen and in HA |
| **Siphon breaks** | A full bucket sits higher than the stand. An anti-siphon hole and a raised outlet stop it draining into the stand with the pump off. |
| **GX12 panel connectors** | Locking, keyed plugs. Cables can't be swapped or pulled loose by accident. |
| **Talking tree** | A speaker box and voice lines. Tap a button in the HA app and the tree talks. See [Talking tree](#talking-tree). |
| **No piezo** | Alerts go to the phone and the touchscreen instead. No local beeps. |
| **Leak probe** under the stand | Water on the floor locks the pump out right away. See [Sensors](#sensors). |
| **Event log** | Plain-sentence events in HA's Logbook for diagnostics. See [Diagnostics (event log)](#diagnostics-event-log). |
| **Simulation mode** | Bench-test the event log, HA, and Grafana with no water. A model of the tree stands in for the sensors. See [Simulation mode (bench testing)](#simulation-mode-bench-testing). |
| **New name: Thirst-O-Matic** | On the lid, the touchscreen splash, and HA entity names. Hostname stays `tree-watering`, so HA keeps the device. |

## Architecture

### Power

![Wiring schematic](docs/diagrams/wiring-schematic.svg)

```text
12 V brick → J0 → F1 (2 A) ─┬─ U2 MP1584 → +5V_P  (pump rail: relay, pump, D1, C2 1000 µF)
                            ├─ U3 MP1584 → +5V    (logic rail: ESP32-S3, sensors, touchscreen, amp, C3 470 µF)
                            └─ D2 1N5822 crowbar to GND (stripe to +12 V)
```

- Both bucks are set to **5.1 V**.
- **Star ground:** grounds join only at J0. Pump current never flows through the logic ground wires.
- **D1 (1N4007)** across the pump soaks up the voltage spike when the motor turns off.
- **D2 (1N5822)** sits across the 12 V input, right after F1. Normally it does nothing. If a reversed (centre-negative) supply is plugged in, D2 holds the input under about 1 V, which protects the bucks. F1 is meant to blow, but may not: a 12 V 3 A supply can go into current limit, or take a long time to blow a 2 A fuse. If nothing powers up, unplug at once, check the plug polarity, then check F1 and D2 before trying again. Keep spare 2 A fuses.
- Label the power supply and the J0 jack **"12V ONLY"**. It's a cheap guard against plugging in the wrong brick.
- The S3 is fed from +5V into its 5V pin. **Do not** power it through its breakout board's own barrel jack.

### Sensors

- **S1 (stand)** and **S2 (bucket)** are CQRobot non-contact sensors stuck to the *outside* of each container. Nothing electrical sits in the water.
- They output 5 V, so each goes through a **4.7k/10k divider** to bring the signal down to ~3.4 V for the S3.
- S2 is read through the ADC. That lets the kit soil probe stand in on the same J3 pins (`reservoir_mode: "capacitive"`), hung in the bucket by the printed `probe_hanger`.
- An unplugged S2 reads as "bucket empty", so a loose cable stops the pump instead of running it dry.
- S2 only says "water" or "empty". The bucket % comes from the [bucket gauge](#bucket-gauge).
- **LK1 (leak probe)** is the spare kit capacitive soil probe, lying flat on the floor (or in a tray) under the tree stand. It plugs into J5.
  - It runs from the S3's **3V3** pin, not 5 V, so its output stays under 3.3 V. No divider needed.
  - AOUT goes straight to GPIO7. It does not touch the main perfboard.
  - **R5 (100k)** pulls GPIO7 to GND at the S3 screw terminal. An unplugged probe reads 0 V, which counts as a leak, so a loose cable stops the pump.
  - Water means a **lower** voltage. Calibrate it with `leak_wet_v` / `leak_dry_v` (see [Firmware settings](#firmware-settings)).
  - It's the same probe that can stand in for S2. If it's the leak probe, it can't also be the bucket probe.

### Display and panel

- **Hosyond 4.0" 320x480 TFT** (DSP1): ST7796S display driver on SPI, FT6336U capacitive touch on I2C (0x38).
- The module has its own 3.3 V regulator, LVC245 level shifter, and backlight transistor. No contrast pot, transistor, or level-shifter chip is needed.
- **Power:** +5V logic rail. The backlight draws ~103 mA.
- **Backlight:** GPIO14, only fully on or off by default. In HA it's a light, and any brightness above 0 is fully on.
- **Dimming is off by default** (`backlight_dimming: "no"`). PWM dimming disturbs the display's ground over jumper wires, so redraws garble or the panel goes white.
  - Before you set it to `"yes"`, add 100–470 µF and 0.1 µF across the display's VCC/GND header pins, plus a second ground wire. See [Display wiring tests](#display-wiring-tests).
- **TN panel:** best viewing angle is 12 o'clock (from above), which suits a box sitting low behind the tree.
- The microSD slot is not used.
- **Firmware:** ESPHome LVGL, landscape 480x320. Needs PSRAM (octal), which is enabled in the config. The UI refreshes every 500 ms.
- **SPI clock:** 20 MHz (`tft_data_rate`). At 40 or 80 MHz the signal corrupts over ~20 cm Dupont leads and the panel fades to white.

**Screens:**

- **Boot splash:** "THIRST-O-MATIC" for 4 s, then four tabs along the bottom.

| Tab | Shows | Controls |
|---|---|---|
| **Home** | Bucket bar (blue > 25%, amber ≤ 25%, red ≤ 10%), %, litres left, and about how many days are left. Tree stand card (green FULL / amber LOW). One line saying what it's doing, or why it isn't pumping. Last watered and today's mL. | **Hold: bucket filled**, **Say something!** |
| **History** | Daily bars for 7 or 30 days (today is on the right), tree day, season total, daily average, and the last six events | **30 days** / **7 days** |
| **Settings** | Current pump flow rate | Auto watering, bucket size, screen sleep time, volume, brightness (hidden unless dimming is on), **Calibrate pump**, **Hold: new tree** |
| **Service** | Stand, bucket, and leak readings, 5 V rail, Wi-Fi, HA link, IP address, uptime. Pump limits and how much of each is used. | **Prime pump (3 s)**, **Hold: restart** |

- **Hold buttons** need a long press, so a stray tap does nothing.
- **Tabs:** change only by tapping the tab buttons. Swiping does not change tabs, and pages don't scroll, so sliders drag cleanly.
- **Synced with HA:** auto watering, bucket size, screen sleep, volume, and brightness (with dimming on). Change them in either place.
- **Pump limits are view-only here, on purpose.** They protect the floor, so a stray tap must not loosen them. Change them in the **Settings** view of the [HA dashboard](#5-home-assistant-dashboard).
- **Events are kept in RAM only.** A reboot clears the list on the History tab. HA keeps the long log (see [Diagnostics](#diagnostics-event-log)).
- **Volume:** 0-100% sets the Voice media player volume when you let go of the slider. 0 = silent.
- **Alert overlay:** sits on top of every tab during a lockout or when the bucket is empty. A new alert wakes the screen at the brightness you set.

| Alert | Shows | Hold the button to |
|---|---|---|
| **LOCKED OUT** (red) | The reason | Clear the lockout |
| **BUCKET EMPTY** (amber) | A reminder to refill | Mark the bucket filled |

- **Details** on an alert opens the Service tab and hides the alert for 2 minutes. Nothing is cleared.
- **Screen sleep:** after 5 min with no touch (the default), the backlight turns fully off and the UI pauses.
  - Change the time on the Settings tab (1, 2, 5, 10, 30, or 60 min, or never) or with **Screen sleep** in HA (0–60 min, 0 = never).
  - A touch wakes it at the brightness you set (fully on without dimming). The waking touch doesn't press anything.
  - An alert wakes the screen the same way and keeps it awake while the alert lasts. After that, the normal sleep time applies.
  - A reboot while the screen is asleep boots with the backlight on, at the remembered brightness.
  - The status LED stays steady while all is OK, so you can tell it's on from across the room.
  - If a wake shows a white screen, press RST, then see [Display wiring tests](#display-wiring-tests).
- **No physical button:** everything is on the touchscreen. Reset is the S3's own RST button, with the lid open.

**First power-up tuning** (in `esphome/tree-watering.yaml`):

- Colours look inverted → flip `invert_colors`.
- Red and blue swapped → flip `color_order`.
- Touches land in the wrong place → adjust the touchscreen `transform`. Default is none: the FT6336U reports in the panel's native portrait frame, and LVGL rotates touch points for `rotation: 90`.
- On-screen text shows boxes → use plain ASCII. The built-in Montserrat fonts only have ASCII plus LVGL symbols, so characters like a middle dot render as boxes.

- Redraws garble, or the screen goes white → see [Display wiring tests](#display-wiring-tests).

- **Status LED** (5 mm, 220 Ω):

| State | LED |
|---|---|
| On, all OK | Steady on |
| Pumping | Flicker |
| Bucket empty | Slow blink (1 s) |
| Lockout | Fast blink (250 ms) |

#### Display wiring tests

**Follow the printable worksheet: [VCC at the left end](docs/screen-tests/screen-tests-vcc-left.pdf) or [VCC at the right end](docs/screen-tests/screen-tests-vcc-right.pdf).** To tell which: lay the display screen up with its pins towards you and find VCC. It has a wiring picture, a checklist, and a results table for each step.

The tests find wiring that lets the screen dim without garbling or going white. You add one fix at a time and test after each.

| Step | Wiring |
|---|---|
| A | Plug the display's 14-pin header into a breadboard (row e, columns 5 to 18), with the same 11 wires. The header has only one GND pin, and a jumper plug holds one wire, so the breadboard makes room for the extra parts. |
| B | Add a second ground wire from the GND column to another S3 GND pin |
| C | Add 0.1 µF (marked 104) across VCC and GND |
| D | Add 470 µF 25 V across VCC and GND, long leg to VCC |
| E | Use the shortest SCK, MOSI, and first GND wires you have, twisted together |

Both settings can be changed for a single flash, with no file edits. From `esphome/`:

```bash
esphome -s tft_data_rate 20MHz -s backlight_dimming yes run tree-watering-sim.yaml --device <ip>
```

- **Test 1 (20 MHz, dimming on)** is the one that matters. Tests 2 and 3 try 40 MHz and are a bonus.
- **When you're done:** put the bench board back on the sim build with default settings (no `-s` options). The board at the tree gets `tree-watering.yaml`.
- **To change the worksheet,** edit `build_worksheet.py`, then run `python3 docs/screen-tests/build_worksheet.py` (needs Google Chrome).

### Bucket gauge

The bucket CQRobot is on/off only, so the level is an **estimate**: pump run time × **Pump flow rate** since the last fill. Logic is the `BucketGauge` struct in `esphome/tree_watering.h`.

- **Mark a fill:** press **Bucket filled** in HA or on the touchscreen. The gauge goes to 100%.
- **Refill auto-detect:** after S2 has read empty, it must read water for **60 s straight** to count as a refill. Brief slosh is ignored.
- **Self-calibration:** after a known fill (touchscreen, HA, or auto-detect), the next time the bucket runs empty the measured usage becomes the new **Bucket usable volume**. It's only accepted if it's 0.25–4× the current value. This also absorbs flow-rate error.
- **Display rules:** 0% when S2 reads empty. Never below 1% while S2 still sees water.
- Gauge state survives a reboot.

**Calibration tip:** set **Pump flow rate** once with **Calibrate pump** on the touchscreen (see [Calibrate the flow rate](#calibrate-the-flow-rate)). Set **Bucket usable volume** roughly (the water above the bucket sensor). It corrects itself after the first fill-to-empty cycle.

### Tree drinking history

With the [siphon broken](#siphon-breaks-required), water only moves when the pump runs. Each run tops the stand back to the same sensor level, so **water pumped ≈ water the tree drank**.

- **Daily history:** the device keeps 30 days of per-day totals. They survive a reboot.
- **Midnight roll:** at midnight (HA time) today's water moves into the history and the daily counters reset.
- **Season:** a running total and day count since the last **New tree (start season)** press. If it was never pressed, the season starts on first boot.
- **New tree** clears the season total and the 30-day history.
- **Accuracy:** every number here is pump time × **Pump flow rate**. Calibrate the flow rate or the totals will be off by the same ratio. A new flow rate applies only to water pumped after the change. Past totals stay as they were.

| HA entity | Unit | Meaning |
|---|---|---|
| Tree drank yesterday | mL | Yesterday's total |
| Tree drank this season | L | Total since the season started |
| Tree daily average | L/d | Season total ÷ days (blank until a full day has passed) |
| Tree day | — | Day number of the season (day 1 = first day) |
| New tree (start season) | button (config) | Resets the season |

**Starting a season:** set up the tree, fill the stand **by hand**, then press **New tree (start season)** in HA or long-press **Hold: new tree** on the Settings tab. That way the first big fill isn't counted as drinking.

### Audio

MAX98357A I2S amp (U4) on GPIO 38/39/40 drives a Dayton DMA105-8 in its own printed box through J4. See [Talking tree](#talking-tree).

### Pin map

GPIO35–37 are left alone. On the N16R8 they're wired to the octal PSRAM.

| GPIO | Function | Notes |
|---|---|---|
| 1 | 5 V rail monitor | ADC1_CH0. R8/R9 10k/10k divider from the S3's 5V pin, so it reads half the rail. |
| 4 | Pump relay IN | HIGH = pump on. Low at boot/reset, so the pump starts off. |
| 5 | Stand sensor S1 | Through R1/R2 divider |
| 6 | Bucket sensor S2 | ADC, through R3/R4 divider |
| 7 | Leak probe LK1 | ADC1_CH6, no divider (probe on 3V3). R5 100k to GND. |
| 8 | TFT LCD_RST | |
| 9 | TFT LCD_RS (DC) | |
| 10 | TFT LCD_CS | |
| 11 | TFT SDI (MOSI) | SPI |
| 12 | TFT SCK | SPI |
| 14 | TFT LED (backlight) | On/off by default, PWM if dimming is on. Module has its own backlight transistor. |
| 15 | Status LED | Via R6 220 Ω |
| 16 | Touch CTP_SCL | I2C (moved from 18: the screw terminal base has no GPIO18 screw) |
| 17 | Touch CTP_SDA | I2C, FT6336U at 0x38 |
| 21 | Touch CTP_RST | |
| 38, 39, 40 | I2S BCLK, LRC, DIN | MAX98357A |

### Connectors

All panel connectors are on the bottom wall of the box, so water can't run in along a cable. They sit 30 mm apart. Left to right:

| Ref | Label | Type | Pinout |
|---|---|---|---|
| J1 | PUMP | GX12 2-pin | 1 +5V_P (switched), 2 GND |
| J5 | LEAK | GX12 3-pin | 1 +3V3, 2 GND, 3 OUT |
| J2 | STAND | GX12 3-pin | 1 +5V, 2 GND, 3 OUT |
| J3 | BUCKET | GX12 3-pin | 1 +5V, 2 GND, 3 OUT |
| J4 | SPKR | GX12 2-pin | 1 SPK+, 2 SPK− |
| J0 | 12V | 5.5×2.1 panel DC jack | Center + |

Inside the box: crimped JST-XH for signals, Dupont to the S3, and blue 5.08 mm screw terminals for power. The buck carrier uses green 2.54 mm terminals, which is fine: the whole 12 V input draws under 1 A.

**Touchscreen wiring** uses the module's 14-pin 2.54 mm header with Dupont leads, so the lid unplugs.

| Module pin | Connects to |
|---|---|
| VCC | +5V (main board T2) |
| GND | GND (main board T2) |
| LCD_CS | GPIO10 |
| LCD_RST | GPIO8 |
| LCD_RS (DC) | GPIO9 |
| SDI (MOSI) | GPIO11 |
| SCK | GPIO12 |
| LED | GPIO14 |
| CTP_SCL | GPIO16 |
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
| Refill recovery allowance | Auto (4–15 runs) | After a bucket refill (S2 goes from empty to water), the no-progress limit rises to this until the stand reads full again. Sized automatically at each refill. Capped at `recovery_cap_ml` (1500 mL of pumping, firmware constant). |
| Hourly cap | 60 s pump time | Reached → **lockout**. During a refill catch-up it pauses the pump until the next hourly window instead. |
| Daily cap | 300 s pump time | Reached → **lockout**, even during a refill catch-up |
| Bucket low | — | Pump held off, and a running pump stops. Clears by itself once S2 reads water again. |
| Leak | 1 s debounce | Water at the floor probe (or probe unplugged) → **lockout** right away. The pump stops, even mid-run. |

- **Lockouts survive a reboot.** The fault code is saved to flash.
- **Safety counters survive a reboot too:** hourly/daily pump time, the no-progress count, and the refill allowance.
  - Each run is saved as a full-length run *before* the relay closes. If the pump keeps browning out the board, the runs add up to a lockout instead of starting from zero each time.
  - Time spent powered off doesn't count toward the hourly/daily windows.
- **Clear a lockout:** press **Clear lockout** in HA, or hold the button on the touchscreen's LOCKED OUT alert. This also resets the hourly/daily counters.
- **Boot state:** the controller assumes the stand is full until a debounced reading says otherwise.
- **Leak lockout:** clearing it while the probe is still wet locks out again.
- **Auto watering off** stops a run in progress. A **Prime pump** run keeps going.
- **Firmware upload over Wi-Fi:** the pump stops before the upload starts, because the upload blocks the safety checks.
- **HA or Wi-Fi down:** the device keeps watering and doesn't reboot itself. (ESPHome's default is to reboot after 15 min.)
- All defaults except debounce are editable in HA and stored on the device. The touchscreen shows the pump limits but can't change them. The refill allowance is sized automatically, and its cap (`recovery_cap_ml`) is a firmware constant.
- **Why the refill allowance exists:** while the bucket is empty, the stand keeps draining, often far below the sensor line (about 1 L overnight). Each run adds only ~100 mL (5 s at 20 mL/s), so 4 runs is not enough to catch up. The event log shows `Catching up after refill: bucket was empty X.X h, up to N runs allowed`.
- **How the allowance is sized** (no per-tree setup):
  - **Missing water** = how long the bucket was empty (S2 empty → water edge, timed by the controller) × the tree's drinking rate.
  - **Drinking rate** = HA **Tree drank yesterday** / 24, or 150 mL/h until a full day is logged.
  - **Water per run** = **Pump flow rate** × max run time (5 s) → 100 mL at the default 20 mL/s.
  - **Allowance** = ceil(1.25 × missing / per-run) + 1 runs. Never below the normal 4. Never more than 1500 mL of pumping (`recovery_cap_ml`), except that the 4-run floor wins: with a very fast pump, 4 runs can top 1.5 L, the same as normal running.
  - **Only a real dry spell counts.** The bucket must read empty for at least 10 minutes (`Config::recovery_min_empty_ms`). Shorter empty readings (sensor flicker, slosh) are not a refill, so they can't reset the no-progress count and dodge the lockout.
  - **Long catch-ups can pause.** If one reaches the hourly cap, it waits for the next hourly window and then continues. The allowance still limits the total.

  | Bucket empty for | Runs allowed (20 mL/s) |
  |---|---|
  | 1 h | 4 |
  | 4 h | 9 (5 with a 40 mL/s pump) |
  | Overnight | 15 (capped, 1.5 L) |

**Known limits:**

- **A stuck relay is not detected.** If the relay contacts weld shut, the pump keeps running and the firmware can't tell. This is an accepted risk for now. A pump-power sense line could catch it in a future rev.
- **The refill allowance can overflow once.** If S1 also failed "dry" while the bucket was empty, up to ~1.5 L (the `recovery_cap_ml` cap) could overflow before the lockout. This is an accepted risk. The leak probe under the stand would usually catch it first.
- **A reboot during an empty spell shortens the allowance.** The empty timer restarts from the reboot, so the allowance can come out smaller than needed. If that ends in a lockout, clearing it (touchscreen or HA **Clear lockout**) gives 4 more runs.

## Talking tree

The tree talks like an over-excited golden retriever: breathless, warm, a bit dopey, and easily distracted. It gasps when the water arrives and begs for pets when you press **Say something!** on the touchscreen.

- **From your phone:** the dashboard's voice card has 8 category buttons and a phrase picker.
- **At the tree:** press **Say something!** on the Home tab.
- **On its own:** thirsty, drinking, full, bucket empty, lockout, and Christmas morning. An optional motion greeting uses any HA motion sensor.
- **Setup:** clips from `voice/generate.sh`, plus the HA package `homeassistant/packages/tree_voice.yaml`.
- **After the first install:** in HA, turn on **Tree voice** and set the quiet hours (e.g. 21:30 to 07:30). You only do this once. HA remembers both across restarts.

Full guide: [voice/README.md](voice/README.md).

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

#### Preview the screens without the board

`esphome/ui-preview.yaml` draws the touchscreen UI on your computer, using the real `ui.yaml` and made-up history. Use it to check layout changes before flashing.

```bash
brew install sdl2
cd esphome
esphome run ui-preview.yaml
```

It saves an image of each tab, the calibration box, and both alerts to `esphome/.esphome/snapshots/ui-preview/` (`.bmp`), then exits.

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

Colour renders (writes `enclosure/previews/colorway/*.png`):

```bash
cd enclosure && uv run python colorway.py
```

Outputs:

- `enclosure/out/*.stl`, `*.3mf`: printable parts. Send the 3MF files to Bambu Studio.
- `enclosure/out/controller.step`, `speaker.step`: assemblies. Open them in FreeCAD to inspect.
- `enclosure/previews/*.png`: rendered previews

Measure the `MEASURE` sizes before printing. See [docs/parts.md](docs/parts.md#measure-before-printing).

### 5. Home Assistant dashboard

`docs/home-assistant/dashboard.yaml` uses built-in cards only. No HACS or add-ons.

| View | Card | Shows |
|---|---|---|
| **Tree** | Gauge + glance | Bucket %, stand, litres left, days left, state, lockout |
| | What it's doing | Status, last event, lockout reason, leak, last watered |
| | Tiles | Tree day, drank so far, per-day average |
| | Statistics graphs | Water per day (30 days) and per hour (last 3 days), bars |
| | History graphs | Season total (30 days); bucket, pump, and stand (24 h) |
| | Controls | Auto watering, Bucket filled, Prime pump, Clear lockout, New tree |
| | Talking tree | Voice player, category buttons, phrase picker, quiet hours |
| **Settings** | Bucket and pump | Auto watering, Bucket usable volume, Pump flow rate |
| | Screen | Display backlight, Screen sleep |
| | Pump limits | Max pump run, Settle time, Max runs without progress, Hourly and Daily pump cap. Only editable in HA. |
| **Service** | Sensors, Pump, Device | Raw sensor readings, run counts, 5 V rail, Wi-Fi, uptime, Prime pump, Clear lockout, Restart |

To install:

1. **Settings > Dashboards > Add dashboard > New dashboard from scratch.**
2. Open it, click the pencil icon, then **three-dot menu > Raw configuration editor**.
3. Paste the file and save.

**Entity IDs:** the file assumes the `thirst_o_matic` prefix (e.g. `sensor.thirst_o_matic_bucket_level`). If HA first added the device as `tree-watering`, your IDs start with `tree_watering`. Either rename them (**Settings > Devices > Thirst-O-Matic > Rename entity IDs**) or find/replace `thirst_o_matic` with `tree_watering` in the file.

HA may also put the area in front of newer entities (`sensor.living_room_thirst_o_matic_*`). Rename those to `thirst_o_matic_*`.

#### Phone alerts

`homeassistant/packages/tree_alerts.yaml` alerts you when something needs attention. Each alert shows in HA's own notifications (the bell in the sidebar), even without a phone, and is also sent to your phone.

| Alert | When |
|---|---|
| Locked out | Any lockout. The message gives the reason. |
| Leak | The leak probe is wet or unplugged. This also locks out, so you get both alerts. |
| Bucket empty | Empty for 1 min |
| Bucket low | Less than a day left, for 5 min |
| Offline | No contact for 10 min |

1. Enable packages in HA if you haven't yet (step 1 in the [voice guide](voice/README.md#home-assistant)).
2. Copy the file to `<config>/packages/` and restart HA.
3. For phone alerts, install the Home Assistant app on the phone and sign in.
4. Test it: run `script.tree_alert` from **Developer tools > Actions**.

- **More than one phone:** phone alerts go to `notify.notify`, which may reach only one of them. To choose, change that action in `script.tree_alert` to `notify.mobile_app_<your_phone>`.
- **Entity IDs:** same `thirst_o_matic` prefix rule as the dashboard.

### 6. Tree setup

The stand is a **Jack-Post Oasis 8 ft**.

#### Pump check and calibration

Last year's pump gets checked before it goes near the tree.

1. **Keep it submerged.** Never run it dry.
2. **Power it from 5 V:** the red/black wires of a cut USB cable, or the 5V pin on the Uno R4.
3. **Flow rate:** time how long it takes to fill a measuring cup. mL ÷ seconds = mL/s. This is a rough check. Set the real value with the steps below.
4. **Lift:** confirm it pushes water up to bucket-rim height (~40 cm).

#### Calibrate the flow rate

Every water number depends on **Pump flow rate**, so do this once the pump and tube are in place. The bucket needs water in it.

1. Hold the outlet end of the tube over a measuring jug.
2. On the touchscreen, open **Settings > Calibrate pump**.
3. Tap **Run pump (3 s)** 2 or 3 times. The pump rests between runs (**Settle time**, 30 s by default), so a tap during the rest starts the next run when the rest ends.
4. Use **-** and **+** to set how many mL are in the jug.
5. Tap **Save**. The new rate shows on the Settings tab and in HA.

- **Auto watering waits** while the calibration box is open. The box closes by itself after 5 minutes without input.
- **The runs are real pump runs.** They count towards the hourly and daily pump caps, and the water is added to today's and the season's totals.
- You can also type a value into **Pump flow rate** in HA.

#### Siphon breaks (required)

The bucket is filled to the top, so its water surface sits **higher** than the stand. Once the tube is primed, it can **siphon**: water keeps flowing with the pump off until the stand overflows. Last year this didn't happen only because the bucket was never filled full.

Both fixes are required:

1. **Anti-siphon hole.** Make a ~1.5 mm hole in the tube *inside* the bucket, above the full-water line, just under the lip. A pushpin or small drill bit works. While pumping it sprays a little back into the bucket. When the pump stops it lets air in and breaks the siphon.
2. **Outlet above the water.** Strap the tube outlet **above** the stand's water line, 2–3 cm below the rim, pointing into the bowl. Never let it sit underwater.

**Bench test:** fill the bucket, run the pump 10 s, then stop it. The outlet should drip briefly and stop. If it keeps flowing, the hole is below the water line or too small.

This also keeps the controller in charge. The safety caps, lockouts, bucket gauge, and drinking stats all assume water only moves when the pump runs.

#### Tube fastening

- **Velcro-strap** the tube to the shaft of one of the stand's 5 eye bolts. No drilling.
- **Re-wrap** the strap after adjusting that bolt.
- **Backup:** `tube_anchor` is a printed push pin for a 1/4" hole drilled in the stand's lip, with slots for the strap. Optional.

#### Start the season

Fill the stand by hand, then press **New tree (start season)** in HA or long-press **Hold: new tree** on the touchscreen's Settings tab. See [Tree drinking history](#tree-drinking-history).

## Firmware settings

Set these substitutions at the top of `esphome/tree-watering.yaml`.

| Substitution | Default | Meaning |
|---|---|---|
| `pump_active_low` | `"false"` | AEDIKO relay with its jumper on H. Use `"true"` for last year's active-low Songle relay. |
| `stand_inverted` | `"false"` | `"false"` = GPIO5 reads HIGH with water. If you set the CQRobot MODE so OUT goes LOW with water, use `"true"`. A cut cable then reads "full" and the pump stays off. |
| `reservoir_installed` | `"true"` | `"false"` if no bucket sensor is fitted. The no-progress lockout still catches an empty bucket. |
| `reservoir_mode` | `"cqrobot"` | `"cqrobot"` (2nd CQRobot on the bucket) or `"capacitive"` (soil probe in the bucket) |
| `reservoir_wet_v` / `reservoir_dry_v` | `"1.0"` / `"1.4"` | Capacitive mode only. Read **Bucket sensor** in HA with the probe in water and in air. Set wet just above the wet reading and dry just below the dry reading. |
| `pin_leak` | `GPIO7` | Leak probe (LK1) input |
| `leak_installed` | `"true"` | `"false"` to run without the leak probe, e.g. on the bench: `esphome -s leak_installed false run esphome/tree-watering.yaml` |
| `leak_wet_v` / `leak_dry_v` | `"1.6"` / `"2.0"` | Defaults are a guess. Read **Leak sensor** in HA with the probe dry, then with its tip in a cup of water. Set wet just above the wet reading and dry just below the dry reading. Water reads lower. |
| `backlight_dimming` | `"no"` | `"no"` = backlight fully on or off, Brightness slider hidden. `"yes"` = PWM dimming. Needs the extra display wiring first (see [Display and panel](#display-and-panel)). |
| `tft_data_rate` | `20MHz` | Display SPI clock. See [Display wiring tests](#display-wiring-tests). |
| `pin_vmon` | `GPIO1` | 5 V rail monitor input (R8/R9 divider) |
| `vmon_installed` | `"true"` | `"false"` if the R8/R9 divider isn't fitted. The sim wrapper sets `"false"`. |
| `vmon_warn_v` | `"4.6"` | Logs an event if the 5 V rail dips below this at pump start |

## Home Assistant entities

The ESPHome `friendly_name` is **Thirst-O-Matic**, so HA prefixes entity names with it (e.g. "Thirst-O-Matic Bucket level").

| Type | Entities |
|---|---|
| Binary sensors | Pump running, Stand water, Reservoir empty, Locked out, Leak (moisture) |
| Text sensors | State, Status (one sentence: what it's doing, or why it isn't pumping), Lockout reason, Event, Reset reason |
| Sensors | Bucket level (%), Bucket remaining (L), Bucket days left (d), Runs today, Water delivered today (mL), Water delivered total (L), Tree drank yesterday (mL), Tree drank this season (L), Tree daily average (L/d), Tree day, Last run duration, Last watered, Wi-Fi signal, Uptime |
| Diagnostic sensors | Bucket sensor (V), Leak sensor (V), Runs without progress, 5V rail (V), 5V min at pump start (V), 5V rail noise (V), Bucket sensor noise (V), Leak sensor noise (V), Stand sensor flips, Bucket sensor flips, Wi-Fi reconnects, Free memory, Loop time. See [Noise and power health](#noise-and-power-health). |
| Light | Display backlight (on/off unless `backlight_dimming` is `"yes"`) |
| Switch | Auto watering |
| Buttons | Clear lockout, Bucket filled, Prime pump (3 s run, ignores the stand sensor), Restart, Safe mode boot |
| Config button | New tree (start season) |
| Config numbers | Max pump run, Settle time, Max runs without progress, Hourly pump cap, Daily pump cap, Pump flow rate (mL/s), Bucket usable volume (L, default 15, range 1–25), Screen sleep (min, default 5, range 0–60, 0 = never) |

Water volumes and the bucket gauge are estimates: pump run time × **Pump flow rate** (default 20 mL/s). [Calibrate the flow rate](#calibrate-the-flow-rate) for better numbers.

**Bucket days left** is the water remaining ÷ the average of up to the last 7 finished days. It's unknown until there's one finished day with watering.

**Upgrading from earlier firmware:** **Water delivered today** and **Water delivered total** restart at 0 once, because they are now stored in mL instead of pump time. The season total and 30-day history are kept.

A ready-made dashboard is in [`docs/home-assistant/dashboard.yaml`](docs/home-assistant/dashboard.yaml). See [Home Assistant dashboard](#5-home-assistant-dashboard).

## Diagnostics (event log)

The **Event** text sensor posts one plain sentence each time something happens. HA's **Logbook** stamps each one with the time, so you get a timeline of what the tree did and why. The default HA recorder keeps 10 days.

| Example event | When |
|---|---|
| `Boot: power on` | Startup. Other causes: `restart`, `crash`, `watchdog`, `brownout (power dipped)`, `other`. |
| `Lockout restored after reboot: <reason>` | Booted while still locked out |
| `Pump on (stand low)` / `Pump on (prime)` | Pump starts |
| `Pump off after 4.2 s (stand full)` | Pump stops. Other reasons: `time limit`, `runtime cap`, `bucket empty`, `lockout`, `auto watering off`, `firmware update` (only seen if the upload fails, since a finished upload reboots the device first). |
| `LOCKOUT: <reason>` / `Lockout cleared` | Lockout set or cleared |
| `Stand full` / `Stand low` | Stand sensor changes |
| `Bucket empty` / `Bucket has water` / `Bucket refilled` | Bucket sensor and gauge |
| `Bucket size learned: 14.2 L usable` | Gauge self-calibration |
| `Catching up after refill: bucket was empty X.X h, up to N runs allowed` | Bucket refilled after running empty. See [Safety behaviour](#safety-behaviour). |
| `Catch-up paused: hourly pump cap reached, continues next hour` | A refill catch-up used up the hourly cap |
| `Leak probe wet` / `Leak probe dry` | Leak probe changes |
| `Auto watering on` / `Auto watering off` | Auto watering switch |
| `Bucket marked full` / `New tree: season started` / `Pump flow rate calibrated` | Someone used that control |
| `5V rail dipped to 4.52 V at pump start` | The logic rail sagged below `vmon_warn_v` when the pump started. See [Noise and power health](#noise-and-power-health). |

Where to see them:

- **History:** HA → the Thirst-O-Matic device page → **Event** history, or the **Logbook**.
- **Live:** the device log tags them `[event]`.

  ```bash
  esphome logs tree-watering.yaml --device 192.168.212.102
  ```

### Noise and power health

Last year the pump dragged the supply down and the controller reset. These diagnostic entities show whether that, or electrical noise on the sensor cables, is happening again. Graph them in HA or Grafana and look for changes when the pump runs.

**How it's measured:**

- **5 V rail:** **R8** and **R9** (10k each) form a divider at the S3 screw terminal: 5V pin → R8 → GPIO1 → R9 → GND. GPIO1 reads half the rail, and the firmware doubles it. No perfboard change.
- **5V rail:** the average over 10 s, taken only while the pump is off.
- **5V min at pump start:** the lowest reading in the 2 s after the relay closes. The firmware takes a fast burst of readings right as the relay closes, when the motor's startup current is highest.
- **Noise sensors** (5V rail, Bucket sensor, Leak sensor): the highest minus the lowest raw ADC reading over 10 s, sampled every 200 ms. A rising value means supply ripple or interference on a cable.
- **Flips** (Stand, Bucket): a running count of raw on/off changes *before* the 3 s debounce. It only goes up (`total_increasing`), so graph the rate per hour in Grafana.
- **Wi-Fi reconnects:** count since boot.
- **Reset reason, Free memory, Loop time:** from ESPHome's `debug` component.

| Symptom | Entity to watch | Healthy | A bad value means |
|---|---|---|---|
| Random reboots | **Reset reason**, `Boot: ...` event | `power on` or `restart` | `brownout (power dipped)` means the 5 V rail sagged |
| Resets or glitches when the pump starts | **5V min at pump start** | Above ~4.8 V | Below 4.6 V logs `5V rail dipped to X.XX V at pump start`. This is the sag behind last year's resets. |
| General power problems | **5V rail** | ~5.0–5.1 V | The logic rail is off. Re-check U3's 5.1 V setting with the multimeter. |
| Ripple on the supply | **5V rail noise** | Under ~0.05 V | Supply ripple or a noisy load on the logic rail |
| Bucket reading jumps around | **Bucket sensor noise** | Under ~0.05 V | Interference on the J3 cable |
| False leak alerts | **Leak sensor noise** | Under ~0.05 V | Interference on the J5 cable |
| Stand or bucket state flickers | **Stand sensor flips**, **Bucket sensor flips** | Near 0 per hour | Bursts while the pump runs: motor noise on the sensor cable. Bursts at other times: sloshing water or a loose connection. |
| HA shows the device offline | **Wi-Fi reconnects**, Wi-Fi signal | 0–1 per day | Weak signal or a router problem |
| Sluggish screen or controls | **Loop time** | Well under 30 ms | Something is blocking the main loop |

The noise and flip numbers rise for real reasons too. Water sloshing during a refill can flip the bucket sensor a few times. Look for patterns that line up with the pump.

**Bench check, no firmware needed:** put the multimeter in **MIN/MAX** mode on the 5 V logic rail (the S3's 5V pin to GND), then prime the pump. The MIN reading is the worst dip. It should stay above ~4.8 V.

## Simulation mode (bench testing)

**Simulation mode** lets you test the whole chain (event log, HA, Grafana) on the bench, with no water and no tree. The real controller code runs unchanged. Only its sensor inputs are fake: they come from a small model of the world (`tree::TreeSim` in `esphome/tree_watering.h`).

### How it works

- **The tree:** drinks from the stand. Default 150 mL/h, more in the afternoon and less at night.
- **The pump:** moves water from a 15 L bucket at the **Pump flow rate** setting.
- **The relay stays OFF.** Nothing real is pumped, even when HA shows **Pump running**.
- **Faster clock:** **Sim speed** (1–20x, default 10x) speeds up the controller clock. At 10x, a day of drinking takes about 2.4 h.
- **Same device:** same device name and entities, so HA history and Grafana dashboards carry over.

The wrapper `esphome/tree-watering-sim.yaml` includes `tree-watering.yaml` as a package and sets `simulate: "true"`. It also sets `leak_installed` and `reservoir_installed` to `"false"`, because the model supplies the leak and bucket readings. It sets `vmon_installed` to `"false"` too, since the bench board has no 5 V divider.

**Heads-up:** daily totals (**Water delivered today**, **Tree drank yesterday**) still roll over at real midnight, not simulated midnight.

### Flash it

```bash
esphome run tree-watering-sim.yaml --device 192.168.212.102
```

**Always flash `tree-watering.yaml` again before installing at the tree.** The sim build never turns the relay on.

**Switching builds resets saved data.** Both builds share the same saved values. So on the first boot after a switch (either direction), the device clears usage stats (today/lifetime water, daily history, season water and start), any saved lockout, the safety counters, and the bucket-used estimate. It also sets **Bucket usable volume** back to 15 L and logs a `Switched to ... build` event. This keeps simulated water from sizing the real refill allowance. After flashing the real build, re-enter your bucket volume if it isn't 15 L.

### HA controls

| Entity | Type | What it does |
|---|---|---|
| **Sim speed** | Number | Clock speed-up, 1–20x |
| **Sim drink rate** | Number (mL/h) | Tree's average drinking rate |
| **Sim leak** | Switch | Water at the floor probe |
| **Sim stand sensor stuck dry** | Switch | S1 always reads dry (cable cut or sensor fell off) |
| **Sim pump dead** | Switch | Relay "clicks" but no water moves |
| **Sim refill bucket** | Button | Fills the bucket back to 15 L |
| **Sim empty bucket** | Button | Empties the bucket |

**Ground-truth sensors** show what is really in the model: **Sim stand water**, **Sim bucket water**, and **Sim spilled** (all mL). Graph them next to **Stand water** and **Pump running** to compare what the controller saw with what actually happened.

### Test scenarios

| Scenario | Do this | Expect |
|---|---|---|
| Normal | Leave it for ~1 h | Pump on/off events every so often. Sim stand water stays near the sensor line. |
| Leak | Turn on **Sim leak** | `LOCKOUT` within ~1 s. Turn it off, then press **Clear lockout**. |
| Dead pump | Turn on **Sim pump dead** | `Level not recovering` lockout after 4 runs |
| Stuck sensor | Turn on **Sim stand sensor stuck dry** | Lockout after 4 runs. **Sim spilled** stays small. |
| Empty bucket, then refill | Press **Sim empty bucket**, wait, then press **Sim refill bucket** | `Bucket empty` and pumping stops. After the refill: `Catching up after refill: bucket was empty X.X h, up to N runs allowed` event, and the stand recovers. N grows with the empty time (4 minimum, 15 max at 20 mL/s). |

The host tests (`bash test/run.sh`) also run the same model against the controller, for 3 simulated days and for each fault.

## Enclosure

`enclosure/enclosure.py` (build123d) is the master copy. Change sizes in its `Params` class, never in the exported files.

![Enclosure assembly](enclosure/previews/assembly.png)

- **Controller box:** 195 × 135 × 58 mm body, 223 mm wide across the mounting ears. Lid adds 3.5 mm.
- **Speaker box:** 140 × 140 × 120 mm.
- **Printer:** Bambu Lab A1. See [Print settings](#print-settings).
- **Screws:** every screw goes into a heat-set insert (`use_inserts = True`). Counts and lengths: [parts list](docs/parts.md#screw-and-insert-counts).
  - **M3 inserts (20):** lid, S3 breakout, speaker box, speaker baffle.
  - **M2 inserts (20):** relay, main board, amp, buck carrier, display, lid board. Add M2 washers on the relay and display (their holes are 3 mm).
  - Set `use_inserts = False` to drive screws straight into the plastic instead.

**Colourway** (renders in `enclosure/previews/colorway/`, from `enclosure/colorway.py`):

| Part | Colour |
|---|---|
| Box | Grass Green |
| Lid | Ivory |
| Accents (paint-filled name and snowflake) | Scarlet |
| Speaker box | Scarlet |
| Speaker baffle | Ivory |
| Speaker grille | Grass Green |

![Colourway hero render](enclosure/previews/colorway/hero.png)

| Part | Purpose |
|---|---|
| `box` | Base: standoffs (S3, relay, main board, buck carrier, amp), GX12 holes on the bottom wall, zip-tie anchors, weep hole, mounting ears. Back engraved "THIRST-O-MATIC v3.2". |
| `lid` | Display window, LED, posts for the display and lid board. Engraved "THIRST-O-MATIC". 4.0" touchscreen window with a recess for the glass and posts for the module. Module sizes were measured Dec 15 and 16. |
| `gasket` | Optional lid seal (TPU) |
| `speaker_box` | Sealed box for the Dayton driver, GX12 socket in the back. The 15 mm rim keeps the sides from bending in; its groove holds a foam cord seal. |
| `speaker_baffle` | Front panel the driver screws into. A tongue on its back fits the box's groove and squeezes the cord. |
| `speaker_grille` | Guard over the cone, held by the driver screws |
| `tube_clip` | Holds the pump tube on the stand rim |
| `tube_anchor` | Optional backup: push pin for a 1/4" hole in the stand lip, with velcro strap slots |
| `probe_hanger` | Hangs the soil probe in the bucket (capacitive mode only) |

### Print settings

For all final parts, in Bambu Studio:

| Setting | Value |
|---|---|
| Printer | Bambu Lab A1, 0.4 mm nozzle |
| Plate | Textured PEI |
| Filament profile | Bambu PLA Matte, profile defaults (220 °C nozzle, 65 °C bed) |
| Process preset | 0.20mm Standard @BBL A1, plus the three changes below |
| Wall loops | **4** (preset default is 2) |
| Infill density | **25%** |
| Infill pattern | **Gyroid** |
| Supports | Off |
| Orientation | Keep each part the way it opens |
| Print dialog | Auto bed leveling on, flow dynamics calibration on, timelapse off |

- **Check the preset and wall loops before every slice.** A 3MF from `enclosure/out` loads the shape only, not these settings. Bambu Studio keeps whatever preset you used last.
- **Don't use 0.12mm High Quality.** It is much slower, and hole fits may differ from the coupon.
- **Print the coupons first** (`fit_test`, `fit_test_screws`), with the same settings and filament as the final parts. `fit_test_screws` is for the M2 inserts: melt one into each size. Set the winning hole sizes in `Params` and rebuild before you print the box, lid or speaker parts.
- **Print `fit_test_joint` before the speaker box and baffle.** It is one corner of their tongue and groove joint. How to test it: [parts list](docs/parts.md#still-to-measure).
- **Print `speaker_box` and `speaker_baffle` as a pair.** Ones printed before Dec 25, 2026 don't fit the new ones: the screws moved and the joint is new. The grille hasn't changed, so reuse it.
- **`speaker_grille` prints face down**, bars on the plate. The other way up, its bars would bridge about 95 mm of air.
- **`gasket` is optional and needs TPU**, so these settings don't apply to it.

Slicer estimates from Dec 17, 2026 (`speaker_box`, `speaker_baffle` and `fit_test_joint`: Dec 25), one part per plate. Times include about 6 min of prep. Hole-size changes will barely move them.

| Part | Time | Filament | Colour |
|---|---|---|---|
| `box` | 4 h 25 min | 198 g | Grass Green |
| `lid` | 2 h 1 min | 69 g | Ivory |
| `speaker_box` | 7 h 36 min | 346 g | Scarlet |
| `speaker_baffle` | 1 h 39 min | 54 g | Ivory |
| `speaker_grille` | 1 h 5 min | 33 g | Grass Green |
| **Five main parts** | **about 17 h** | **700 g** | |
| `fit_test_joint` (coupon) | 41 min | 18 g | — |
| `tube_clip` | 20 min | 3 g | — |
| `tube_anchor` (optional) | 15 min | 3 g | — |
| `probe_hanger` (capacitive mode only) | 28 min | 17 g | — |

### Previews

| | |
|---|---|
| ![Box connectors](enclosure/previews/box-connectors.png) | ![Box interior](enclosure/previews/box-interior.png) |
| ![Lid front](enclosure/previews/lid-front.png) | ![Lid underside](enclosure/previews/lid-underside.png) |
| ![Speaker box](enclosure/previews/speaker.png) | ![Tube clip](enclosure/previews/tube-clip.png) |
| ![Tube anchor](enclosure/previews/tube-anchor.png) | |

## Repo layout

| Path | Contents |
|---|---|
| `esphome/tree-watering.yaml` | ESPHome config: pins, entities, display, control loop |
| `esphome/ui.yaml` | Touchscreen layout and refresh |
| `esphome/tree_ui.h` | Text and number helpers for the touchscreen and the **Status** entity (plain C++, shared with the tests) |
| `esphome/ui-preview.yaml` | Draws the touchscreen UI on a computer and saves images |
| `esphome/tree-watering-sim.yaml` | Simulation mode wrapper: fake sensors from a model, relay off, Sim controls in HA |
| `esphome/tree_watering.h` | Safety controller and bucket gauge (plain C++, shared with the tests) |
| `esphome/secrets.yaml.example` | Template for `secrets.yaml` (git-ignored) |
| `test/` | Host unit tests for the controller |
| `enclosure/` | build123d model, colourway renders, build script, previews |
| `docs/parts.md` | Bill of materials, measurements, build tips |
| `docs/diagrams/` | Diagram generator and SVG output |
| `docs/screen-tests/` | Display wiring test worksheet (PDF) and its generator |
| `docs/home-assistant/dashboard.yaml` | HA dashboard (built-in cards) |
| `homeassistant/packages/tree_alerts.yaml` | HA package: alerts in HA and on your phone |
| `homeassistant/packages/tree_voice.yaml` | HA package: talking tree |
| `docs/marketing/` | Just-for-fun Thirst-O-Matic ad and screen UI mockup |
| `legacy/arduino/` | Last year's Arduino UNO sketch and its tests |
| `legacy/v1-2025.md` | Last year's (2025) solar build: wiring, power, open issues |

Full parts list and build tips: [docs/parts.md](docs/parts.md).
