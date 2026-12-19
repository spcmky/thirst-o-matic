"""07 Lid and screen: DSP1 into the lid, lid board on its posts, the 14-pin screen cable (W12), the LED wires (W11)."""
from build_boards import DSP_DEST, DSP_PINS
from kit import (BLK, GREY, GRN, RED, ROOT, BOX, block, callout, cover, lines, new_svg, page, picture, screws, ticks, wire)

NAME, TITLE = "07-lid-and-screen", "Thirst-O-Matic tutorial 7: lid and screen"
PREV = ROOT / "enclosure/previews"
# the colours the screen-tests worksheet used, so the bench wiring and the final cable match
COLOURS = {"VCC": ("#dc2626", "red"), "GND": ("#111827", "black"), "LCD_CS": ("#ea580c", "orange"), "LCD_RST": ("#92400e", "brown"),
           "LCD_RS": ("#ca8a04", "yellow"), "SDI(MOSI)": ("#2563eb", "blue"), "SCK": ("#16a34a", "green"), "LED": ("#9333ea", "purple"),
           "CTP_SCL": ("#0891b2", "teal"), "CTP_RST": ("#64748b", "grey"), "CTP_SDA": ("#db2777", "pink")}


def screw_name(s3):
    return DSP_DEST.get(s3) or (s3 if not s3.isdigit() else f"S3 GPIO{s3}")


def pic_harness():
    s = new_svg(790, 430)
    s.rect(30, 20, 46, 14 * 27 + 10, fill="#1f2937", rx=4)
    s.text(53, 14, "1×14 housing", 12, "middle", "800")
    for i, (name, s3, _) in enumerate(DSP_PINS):
        y = 38 + i * 27
        s.text(18, y + 4, str(i + 1), 11, "end", "800", GREY)
        if s3:
            col, cname = COLOURS[name]
            s.rect(42, y - 7, 22, 14, fill="#cbd5e1", rx=2)
            wire(s, [(64, y), (330, y)], col, 5)
            s.rect(330, y - 4, 22, 8, fill="#d97706", rx=2)
            s.text(80, y - 6, f"{name}", 10.5, "start", "800", col)
            s.text(370, y + 4, f"{screw_name(s3)}", 12.5, "start", "800")
            s.text(520, y + 4, cname, 12, "start", "700", GREY)
        else:
            s.text(80, y + 4, f"{name}: empty", 10.5, "start", "700", "#94a3b8")
    s.text(200, 415, "Dupont female, crimped", 12, "middle", "700", GREY)
    s.text(370, 415, "lands on", 12, "start", "800")
    s.text(520, 415, "colour", 12, "start", "800")
    lines(s, 610, 60, ["*Pin 1 is marked", "on the screen's board", "next to the header.", "Check the printed names", "match this list before", "you crimp.", "",
                       "*Length: 20 to 25 cm.", "Long enough to set the lid", "down beside the box, no", "longer: the screen's data", "wires are fast and don't", "like long runs."], 12.5)
    return s.markup()


def pic_w11():
    s = new_svg(790, 230)
    s.rect(30, 40, 220, 150, fill="#f1e6c8", stroke="#a88b4a", sw=2, rx=8)
    s.text(140, 120, "lid board", 14, "middle", "800")
    t = screws(s, 60, 80, ["GND", "LED"], vertical=True, pitch=34, body="#22c55e", side="right")
    block(s, 520, 10, 220, 70, "Main board T3", "− screw, beside the amp's GND wire", fill="#fde68a")
    block(s, 520, 140, 220, 70, "S3 breakout", "GPIO15 screw (left row)", fill="#bfdbfe")
    wire(s, [t["GND"], (20, 80), (20, 20), (400, 20), (400, 45), (520, 45)], BLK)
    wire(s, [t["LED"], (8, 114), (8, 210), (420, 210), (420, 175), (520, 175)], GRN)
    s.text(440, 40, "GND", 12, "start", "800")
    s.text(440, 170, "GPIO15", 12, "start", "800", GRN)
    lines(s, 270, 120, ["W11: 2 wires,", "same length as W12"], 12.5)
    return s.markup()


def sections():
    rows = [(str(i + 1), name, screw_name(s3) if s3 else "<i>empty</i>", COLOURS[name][1] if s3 else "")
            for i, (name, s3, _) in enumerate(DSP_PINS)]
    return [
        cover("Lid and screen: what you are building",
              "The touchscreen and the LED board live on the lid. Thirteen wires join them to the S3 and the main board, with enough slack that the lid can sit beside the box.",
              picture(PREV / "lid-underside.png", 790, 400),
              [("1", "DSP1: the 4.0\" touchscreen"), ("1", "Lid board from tutorial 2"),
               ("4", "M2 × 6 screws + 4 M2 washers (screen). <b>Not longer</b>: the posts are 5.5 mm deep"),
               ("2", "M2 × 8 screws (lid board)"), ("4", "M3 × 6 screws (lid onto the box)"),
               ("11", "Dupont female contacts and a 1×14 housing (or 11 single housings)"),
               ("", "22 to 26 AWG wire in the 11 colours below, 2 more wires for the LED"),
               ("", "Zip ties, crimper, stripper, small screwdriver, meter")],
              ["Brick unplugged.", "The screen's glass is thin: no pressure on it, no overtightening near it.",
               "Keep the screen's protective film on until the lid is closed.",
               "Leave slack so nothing pulls when the lid comes off."], h="3.4in",
              before="tutorials 2, 4 and 6."),
        page(1, "Screen into the lid", "The glass sits in a 1 mm recess, the circuit board on four posts.", picture(PREV / "lid-underside.png", 790, 420),
             ["Lid face down on a soft towel.",
              "Lower the screen in, <b>glass first</b>, so that seen from the front of the lid its 14-pin header is on the <b>right</b>. The glass drops into the recess. (The firmware draws the picture that way up, and this screen looks best from above.)",
              "4 × <b>M2 × 6</b> with an M2 washer under each head. Turn each one until it just stops, then stop. The thin post walls crack if you force them.",
              "Press lightly on the board's corners: no rocking."], h="4.2in"),
        page(2, "Lid board on its posts", "Two screws, then check the LED reaches its hole.", picture(PREV / "lid-underside.png", 790, 420),
             ["Lid board onto its 2 posts, parts side toward the lid, LED into its hole. 2 × <b>M2 × 8</b>.",
              "Look at the lid from the front: the LED dome should sit in its hole, near flush.",
              "Too low or crooked? Take the board off, reheat one LED leg at a time and slide the LED up or straighten it. Refit."], h="4.2in"),
        page(3, "W12: the screen cable", "Eleven wires, Dupont at the screen end, bare tinned ends at the S3 and main board.", pic_harness(),
             ["Cut 11 wires, 20 to 25 cm, in the colours shown. Write each one's name on masking tape at the bare end.",
              "Crimp a Dupont female on one end of each (tutorial 0, page 7). Tug test.",
              "Push them into the 1×14 housing in the pin order shown, latch side the same way on all. Leave positions 9, 13 and 14 empty.",
              "Strip 6 mm at the other ends and tin them."], h="4.5in",
             learn=("Why the order matters", "the housing goes onto the header only one way round. Pin 1 of the housing must meet pin 1 on the screen. Mark it with a dot of marker.")),
        page(4, "Plug in and land W12", "Screen end on, then each wire under its screw.", None,
             ["Push the housing onto the screen's header, pin 1 to pin 1.",
              "Land each signal wire on its S3 screw using the table. Each S3 screw here takes just this one wire.",
              "Red <b>VCC</b> → main board <b>T2 +</b>, twisted with the wire to the S3 already there. Black <b>GND</b> → <b>T2 −</b> the same way. (The S3's own 5V screw is already full.)",
              "<b>Only if</b> your screen-tests worksheet only came good at step C or D: solder the 0.1 µF (and at D the 470 µF too, long leg to VCC) across the <b>VCC</b> and <b>GND</b> pin joints on the back of the screen's board. Legs short, sleeved.",
              "<b>Only if</b> it only came good at step B or later (the steps build on each other): solder a black wire to the screen's GND pin joint on the back, and run it to main board <b>T1 −</b>. That's the one GND screw with room."],
             extra=ticks(rows, head=["Pin", "Screen", "Lands on", "Colour"], cls="small")),
        page(5, "W11: LED wires", "Two wires from the lid board's T7: ground to the main board, signal to the S3.", pic_w11(),
             ["T7 <b>GND</b> → main board <b>T3 −</b>, twisted with the amp's GND wire there. (Both S3 GND screws are full.)", "T7 <b>LED</b> → S3 <b>GPIO15</b>.",
              "Same length as W12, so both cables fold the same way."], h="2.6in"),
        page(6, "Close the lid", "Slack loops first, then four screws.", picture(ROOT / "enclosure/previews/assembly.png", 790, 420),
             ["Bundle W11 and W12 with a zip tie near the S3, leaving a loose loop between there and the lid.",
              "Lid beside the box: nothing pulls tight. Lid on the box: nothing gets pinched at the rim.",
              "4 × <b>M3 × 6</b> into the lid bosses. Snug, not tight.",
              "Peel the screen's protective film. Next: tutorial 8, the speaker box."], h="4.2in"),
    ]
