# Talking tree

The tree talks like an over-excited golden retriever: breathless, warm, a bit dopey, and easily distracted. It gasps when the water arrives and begs for pets when you press **Say something!** on the touchscreen.

**How it works:** the Thirst-O-Matic's ESP32-S3 drives an I2S amp and a speaker in its own box. Home Assistant holds the voice clips and decides when to play them. The firmware only plays what it's sent.

> The voice is cosmetic. No safety logic depends on it, and watering works the same with the speaker unplugged or the voice turned off.

![Flow of a voice line: phone app, watering events, motion, or a panel press reach Home Assistant, which picks a clip and sends it to the ESP32-S3, amp, and speaker box](./diagrams/voice-flow.svg)

## What it does

The main use is **you, tapping a button in the HA phone app**. The tree also speaks on its own for a few events.

| Trigger | Category | Notes |
|-------|----------|-------|
| HA app dashboard button | any | Plays right away. Skips quiet hours and the **Tree voice** toggle |
| Touchscreen **Say something!** (Home tab) | `pet` | Ignores quiet hours |
| Stand runs low | `thirsty` | Starts the drink cycle |
| Pump starts | `drinking` | Only if the pump starts within 2 min of `thirsty` |
| Stand reads full | `full` | Only if the stand fills within 10 min of the pump starting |
| Bucket empty | `bucket_empty` | After 1 min of empty, then every 2 h until refilled |
| Lockout | `lockout` | |
| Christmas morning | `christmas` | Dec 25, when quiet hours end |
| Motion near the tree (optional) | `greeting` | Off by default. At most once per 30 min |

- **Drink cycle:** speaks once per cycle (thirsty, drinking, full), then waits a 10 min cooldown. This stops repeats when a refill takes several pump runs or the sensor bobs around the line.
- **Quiet hours:** you set these once in HA (see [Home Assistant](#home-assistant)). They apply to every automation except the screen's **Say something!** button, since someone is standing right there.
- **Extra categories** (`greeting`, `decorating`, `cat`, `vacuum`, `presents`, `goodnight`, `curb`) only play on request, or on motion for `greeting`.

## Hardware

### Parts

| Ref | Part | Notes |
|-----|------|-------|
| U4 | MAX98357A I2S amp breakout | Class-D, mono. Inside the controller box |
| J4 (SPKR) | GX12 2-pin panel socket | Pin 1 SPK+, pin 2 SPK− |
| LS1 | Dayton DMA105-8, 4", 8 Ω | In its own printed speaker box |

### Wiring

| MAX98357A | Connects to |
|-----------|-------------|
| BCLK | GPIO38 |
| LRC | GPIO39 |
| DIN | GPIO40 |
| VIN | +5V logic rail |
| GND | GND |
| SD, GAIN | Leave unconnected (amp on, mono mix, 9 dB gain, ~1.4 W into 8 Ω) |
| OUT+, OUT− | J4 only |

- The amp's output is **bridged**. Never tie OUT+ or OUT− to GND.
- Pins are set in the `pin_i2s_*` substitutions in `esphome/tree-watering.yaml`.
- Full schematic: block E in [`docs/diagrams/wiring-schematic.svg`](../docs/diagrams/wiring-schematic.svg).

### Speaker box

Three printed parts, all from `enclosure/` (see **Enclosure** in the [main README](../README.md#enclosure)):

| Part | Role |
|------|------|
| `speaker_box` | Sealed box for the driver, GX12 socket in the back |
| `speaker_baffle` | Front panel the driver screws into. Tongue and groove joint to the box, sealed with foam cord |
| `speaker_grille` | Guard over the cone, held by the driver screws |

Run a 2-core cable with GX12 plugs from the box to **J4** on the controller.

## Firmware

Flash over OTA as usual. The voice parts of `esphome/tree-watering.yaml`:

- **Media player "Voice"**: plays 22050 Hz mono WAV through its announcement pipeline. Home Assistant transcodes the MP3 clips to that format on the fly.
- **Buffers:** the defaults. The S3 (N16R8) has 8 MB PSRAM, so there's no need to shrink them.
- **Volume:** starts at 60%, max 100%. The 4" driver handles the amp's full output.
- **Event "Panel button"**: fires `screen_talk` when **Say something!** is pressed on the touchscreen. The name is kept from the old physical button, which is gone.

## Make the clips

The lines live in `voice/lines.tsv` (category, clip id, text). `voice/generate.sh` renders them to MP3 with ElevenLabs.

```bash
export ELEVENLABS_API_KEY=...
export ELEVENLABS_VOICE_ID=...
voice/generate.sh              # renders missing clips to voice/clips/
voice/generate.sh --dry-run    # list what would render; no key needed
voice/generate.sh --force pet_01 thirsty_02   # re-render just these
```

Then copy `voice/clips/*.mp3` to `<config>/media/tree_voice/` on Home Assistant (the Samba or SSH add-on works).

| Variable | Default | Purpose |
|----------|---------|---------|
| `ELEVENLABS_API_KEY` | required | API key |
| `ELEVENLABS_VOICE_ID` | required | Voice to use |
| `ELEVENLABS_MODEL` | `eleven_v3` | v3 understands the `[gasps]` style tags |
| `ELEVENLABS_STABILITY` | `0.5` | v3 takes `0.0` (creative), `0.5`, or `1.0` (robust) |
| `OUT_DIR` | `voice/clips` | Output folder |

Tips:

- **Bracket tags** like `[panting]` or `[slurping]` are delivery cues for `eleven_v3`. They aren't spoken.
- **Finding the voice:** design a custom one in ElevenLabs **Voice Design** with a prompt like "young, breathless, warm, goofy, excitable". Audition it by running `--force` on a couple of ids before rendering the whole set.

### Adding a line

1. Add a row to `voice/lines.tsv`. The clip id must start with its category (`cat_03`).
2. In `homeassistant/packages/tree_voice.yaml`, update all three lists:
   - the `clips` map in `script.tree_voice_say`
   - the `input_select.tree_voice_phrase` options (same order as the TSV)
   - the `category` selector options (only if it's a new category)
3. Render, copy the MP3, and run `bash test/run.sh`. It fails if any of these drift apart.

## Home Assistant

1. Enable packages in `configuration.yaml`:

   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```

2. Copy `homeassistant/packages/tree_voice.yaml` to `<config>/packages/`.
3. Restart Home Assistant.
4. Check the entity ids match. The package assumes HA named the device **Thirst-O-Matic**:
   - `media_player.thirst_o_matic_voice`
   - `event.thirst_o_matic_panel_button`
   - `binary_sensor.thirst_o_matic_stand_water`, `_pump_running`, `_reservoir_empty`, `_locked_out`

   If HA first added the device as `tree-watering`, your ids start with `tree_watering_`. Search and replace `thirst_o_matic_` in the package.

5. Turn on **Tree voice** and set the quiet hours (try 21:30 to 07:30). On first install the toggle is off and both times are 00:00. You only do this once: HA remembers your settings across restarts.

What the package adds:

| Entity | Purpose |
|--------|---------|
| `input_boolean.tree_voice_enabled` ("Tree voice") | Master on/off for the automations. Off on first install |
| `input_boolean.tree_voice_motion` ("Tree voice on motion") | Motion greeting on/off. Off by default |
| `input_datetime.tree_voice_quiet_start` / `_end` | Quiet hours. Both 00:00 on first install |
| `input_select.tree_voice_phrase` ("Tree phrase") | Pick any clip by id |
| `script.tree_voice_say` | Say a `clip`, or a random line from a `category` |
| `script.tree_voice_say_selected` | Say whatever "Tree phrase" is set to |

Calls to `script.tree_voice_say` queue up (up to 4), so lines wait their turn instead of cutting each other off.

## Make it talk from your phone

This works from the HA app anywhere, not just on your home network.

### Dashboard card

The **Talking tree** card is already in `docs/home-assistant/dashboard.yaml`. Install that dashboard (main README, **Quick start > 5**) and you get:

| Part | What it does |
|------|--------------|
| Media control | Volume and stop for the **Voice** player |
| 8 buttons | Pet me, Hello, Presents, Cat!, Decorating, Vacuum, Goodnight, Thirsty. Each plays a random line from that category |
| Tree phrase + **say selected** | Pick one exact clip, then play it |
| Tree voice / Tree voice on motion | Toggle the automations and the motion greeting |
| Quiet from / until | Set quiet hours |

The **Tree voice** toggle only mutes automations (events, the screen's **Say something!**, Christmas, motion). The dashboard buttons call the script directly, so they always play.

### From automations or Developer tools > Actions

```yaml
# A specific line
action: script.tree_voice_say
data:
  clip: cat_01
```

```yaml
# A random line from a category
action: script.tree_voice_say
data:
  category: goodnight
```

Direct calls to the script skip both quiet hours and the **Tree voice** toggle.

## Optional: greet people walking past

The controller has no motion hardware. This uses a motion sensor you already have in HA.

1. In `tree_voice.yaml`, find the `tree_voice_motion_greeting` automation.
2. Replace the placeholder `binary_sensor.living_room_motion` with your sensor near the tree.
3. Restart HA, then turn on **Tree voice on motion**.

- Plays a `greeting` line.
- Respects quiet hours and the **Tree voice** toggle.
- At most one greeting per 30 min.

## Testing

```bash
bash test/run.sh
```

This runs the controller unit tests, then `test/voice_test.py`, which checks:

- every `lines.tsv` row is well formed and ids are unique and category-prefixed
- every event category has lines
- the script's clip map, the phrase picker, and the category selector all match `lines.tsv`
- automations only use categories that exist
- `generate.sh --dry-run` lists every clip
