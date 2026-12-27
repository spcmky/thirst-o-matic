"""04 Inserts and mounting: heat-set inserts in every printed part, then each board into the box."""
import sys

from kit import (HERE, image, box_map, BLK, DOCS, GREY, GRN, RED, ROOT, arrow, callout, cover, inline_svg, lines, new_svg, page, picture, ticks)

NAME, TITLE = "04-inserts-and-mounting", "Thirst-O-Matic tutorial 4: inserts and mounting"
LAYOUT = DOCS / "assembly/box-layout.svg"
PREV = ROOT / "enclosure/previews"
sys.path.insert(0, str(DOCS / "assembly"))
import build_insert_map  # noqa: E402


def pic_insert():
    s = new_svg(790, 380)
    s.text(10, 24, "Heat-set insert, cut in half", 16, weight="800")
    for i, (t, depth) in enumerate((("1. Sit it on the hole", -1), ("2. Iron on top, let it sink", 0.5), ("3. Flush: lift straight up", 1))):
        x = 40 + i * 250
        s.text(x + 90, 56, t, 14, "middle", "800")
        s.rect(x + 30, 200, 120, 130, fill="#cbd5e1", stroke="#64748b", sw=2)             # post
        s.rect(x + 74, 200, 32, 100, fill="#ffffff", stroke="#64748b", sw=1.5)              # hole
        top = 200 - 44 + depth * 44
        s.rect(x + 70, top, 40, 44, fill="#fbbf24", stroke="#78350f", sw=2, rx=3)
        for k in range(4):
            s.line([(x + 70, top + 6 + k * 10), (x + 110, top + 10 + k * 10)], "#b45309", w=2)
        if i < 2:
            s.line([(x + 90, top - 6), (x + 90, top - 50)], "#94a3b8", w=10)
            s.add(f"<polygon points='{x + 82},{top - 6} {x + 98},{top - 6} {x + 90},{top + 4}' fill='#94a3b8'/>")
            arrow(s, (x + 140, top - 60), (x + 140, top - 10), RED)
        if i == 1:
            s.text(x + 150, top - 30, "no twisting", 12, weight="700", color=RED)
    lines(s, 40, 350, ["Iron at about 220 °C with the insert tip. Let the heat do the work: light pressure, 5 to 10 seconds."], 13)
    return s.markup()


def pic_amp():
    """The amp as it comes: board, 7-pin header and green terminal, loose. Labels from the board's own print."""
    s = new_svg(790, 380)
    k = 0.8
    s.add(image(HERE / "img/amp-parts.jpg", 531 * k, 1000 * k, 40, -176))
    for (px, py), (lx, ly), text in (((250, 63), (470, 40), ["7-pin header"]),
                                     ((263, 162), (470, 120), ["Speaker terminal (green)"]),
                                     ((191, 313), (470, 200), ["Pin row, printed on the board:", "LRC BCLK DIN GAIN SD GND Vin"]),
                                     ((278, 300), (470, 270), ["Terminal outline: − at the top,", "+ at the bottom"])):
        callout(s, (px, py), (lx, ly), text, BLK, 13)
    return s.markup()


def pic_relay():
    """Both ends of the relay, as printed on the user's module."""
    s = new_svg(790, 330)
    s.add(image(HERE / "img/relay-inputs.jpg", 230 * 330 / 370, 330, 20, 0))
    s.add(image(HERE / "img/relay-outputs.jpg", 170 * 330 / 260, 330, 250, 0))
    lines(s, 500, 30, ["*Left photo: input end", "Screws DC+, DC−, IN.", "The jumper is the black block", "beside them, between L and H.", "",
                       "*Right photo: switch end", "Screws NO, COM, NC.", "", "Each name is printed under", "its screw: go by the print."], 13)
    return s.markup()


def sections():
    insert_box, insert_lid = build_insert_map.build()
    return [
        cover("Inserts and mounting: what you are doing",
              "Brass inserts melted into the printed posts give every screw a real thread. Then each board is screwed into the box.",
              box_map(),
              [("20", "M3 × 4 × 5 heat-set inserts (the 4 mm long ones)"), ("20", "M2 × 4 × 3.2 heat-set inserts (the 4 mm long ones)"),
               ("4", "M3 × 6 screws + 4 M3 washers: S3 breakout"), ("14", "M2 × 6 screws: relay 4, main board 4, buck carrier 4, amp 2"),
               ("4", "M2 washers: relay"), ("", "Printed box, lid, speaker box and speaker baffle"),
               ("", "Iron with the insert tip, small Phillips or hex driver, tweezers")],
              ["<b>Short inserts only</b>: 4 mm long. Longer ones leave nowhere for the melted plastic to go.",
               "Don't overtighten: the threads are in brass, but the posts are plastic.",
               "<b>Screw lengths matter.</b> An M3 × 8 in a 6 mm deep insert hole bottoms out before it clamps.",
               "Unplug the iron when you're done: the insert tip stays hot a long time."],
              h="4.1in", note="Looking down into the box, connector wall at the bottom. Orange circles: M3 inserts. Grey circles: M2 inserts.",
              before="tutorials 1 and 3, all parts printed."),
        page(1, "Melt in an insert", "Practise on a scrap print or a spare post first.", pic_insert(),
             ["Pick the insert by the hole: M3 inserts in the wide holes, M2 in the narrow ones. Set it on the hole, <b>knurled end up, narrow end down</b>.",
              "Iron straight down on the insert. It sinks by itself in 5 to 10 seconds.",
              "Stop when it's flush with the top of the post. Lift the iron straight up.",
              "Leave it 30 seconds to cool before touching or screwing into it.",
              "Went in crooked? While it's still hot, put the iron back and gently straighten it, or pull it out and try again."],
             learn=("Why inserts?", "A screw driven straight into plastic strips its hole after a few turns. Brass threads last for years of opening the lid."),
             h="3.9in"),
        page(2, "Inserts in the box", "Eight M3 and fourteen M2. The boards go in later: their outlines show which posts are which.", insert_box,
             ["Turn the box so the row of connector holes is nearest you, like the map.",
              "<b>M3 (orange):</b> the 4 tall posts in the corners, then the 4 S3 breakout posts, top-left.",
              "<b>M2 (grey):</b> relay 4, main board 4, buck carrier 4, amp 2.",
              "Nothing goes where there's a red cross.",
              "Count when you're done: 8 M3, 14 M2."], h="6.3in"),
        page(3, "Inserts in the lid", "Six M2: four for the screen, two for the lid board.",
             [(insert_lid, "5.2in"), (picture(PREV / "lid-underside.png", 790, 520), "2.3in")],
             ["Lay the lid face down, screen window to the right, like the map and the picture.",
              "<b>M2:</b> the 4 screen posts. One side of each post is flat and thin: go gently, keep the iron straight, and don't let melted plastic bulge out toward the window.",
              "<b>M2:</b> the 2 lid board posts on diagonal corners.",
              "Look through the window from the front: no bulges or strings near the glass recess."]),
        page(4, "Inserts in the speaker box and baffle", "Twelve M3.", picture(PREV / "speaker.png", 790, 520),
             ["<b>M3:</b> the 8 holes in the speaker box rim: 4 corners and the middle of each side. Keep melted plastic out of the groove beside them.",
              "<b>M3:</b> the 4 wide holes in the <b>back</b> of the baffle (the flat panel with the big round hole). They go in from the back, not the front.",
              "Count: 12 M3 here, 20 M3 in all."], h="5.0in"),
        page(5, "Thread-check every insert", "Finds a crooked insert now, not with a board in the way.", None,
             ["Run the matching screw into each insert by hand, then back out. It should turn smoothly. Stop when it touches bottom: forcing it pushes the insert out.",
              "Tight or crooked? Reheat that insert and straighten it.",
              "Done: 40 inserts."]
             , extra=ticks([("Box", "8 M3 + 14 M2", "M3 × 6 and M2 × 6"), ("Lid", "6 M2", "M2 × 6 (screen), M2 × 8 (lid board)"),
                            ("Speaker box", "8 M3", "M3 × 8"), ("Baffle", "4 M3", "M3 × 16 (from the front, through the grille)")],
                           head=["Part", "Inserts", "Test screw"])),
        page(6, "S3 breakout", "The screw-terminal board the ESP32-S3 plugs into. Top-left of the box.", box_map("s3"),
             ["Breakout <b>without</b> the S3 plugged in, screw terminals along the long sides.",
              "Line its 4 holes up with the 4 M3 posts. It fits two ways round: pick the one that puts the S3's USB socket nearest the open middle of the box, so a USB cable can reach it later.",
              "4 × <b>M3 × 6</b> with an M3 washer under each head (the board's holes are big). Snug, not tight.",
              "Plug the ESP32-S3 in later, in tutorial 6."], h="5.0in"),
        page(7, "Relay K1", "Top-right. Check its jumper while you can still see it.", [(pic_relay(), "2.9in"), (box_map("relay"), "3.4in")],
             ["Find the little jumper beside the DC+, DC−, IN screws. It must join the middle pin to the <b>H</b> pin (high = on).",
              "It fits either way round. Pick the way that leaves both its screw blocks (DC+ DC− IN, and NO COM NC) easy to reach with a screwdriver.",
              "4 × <b>M2 × 6</b>, each with an <b>M2 washer</b> (the relay's holes are 3 mm)."], h="5.0in",
             learn=("Jumper on H", "means the relay switches on when the S3 sends a high signal. On L it would run the pump whenever the S3 is off or restarting.")),
        page(8, "Main board and buck carrier", "Middle and right. Mind which way round each goes.", box_map("main", "carrier"),
             ["Main board: <b>T1–T4 face away from the connector wall</b>, T5 and T6 face it. 4 × <b>M2 × 6</b>.",
              "Buck carrier: <b>IN terminals toward the connector wall</b> (toward J0), U3 on the left, U2 on the right. 4 × <b>M2 × 6</b>.",
              "Look under each board: no solder joint touches a post or the floor."], h="5.0in"),
        page(9, "Solder the amp's header and terminal", "The amp comes with its parts loose. Two quick jobs before it goes in.", pic_amp(),
             ["<b>Header:</b> plastic strip on the printed side, short ends down through the 7 holes, long pins pointing <b>up</b>. Hold it with tape.",
              "Turn it over. Solder one end pin, check the header stands straight, then the other 6. No bridges between pins.",
              "<b>Terminal:</b> into the 2 holes inside the drawn outline, on the printed side, <b>wire openings facing the board's edge</b> (out, not across the board). Solder underneath.",
              "Clip anything longer than 3 mm under the board."], h="3.9in"),
        page(10, "Amp U4 into the box", "The small board, top-middle, on two posts and a rest.", box_map("amp"),
             ["2 × <b>M2 × 6</b> through the two holes at its green-terminal end. The header edge rests on the round post.",
              "Green speaker terminal faces the right, toward the bucks.",
              "Done: every board is in. Next, tutorial 5: power wiring."], h="5.0in"),
    ]
