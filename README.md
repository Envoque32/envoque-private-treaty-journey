# The Private Treaty Guide: the journey

The Ènvoque Private Treaty Guide as a full-width scrolling journey. Stage 2 of 2 (the print replica is a separate repo, envoque-private-treaty-guide). Sibling of envoque-auction-journey: same engine and checks.

Concept: move quietly, strike with purpose. Pencil to ink: one thin line along the bottom starts as a light dashed pencil line, firms as the chapters prepare you, and turns to solid ink at Exchange.

Built in stages A to E, each verified and pushed before the next.

* Stage A (this release): intro, The meaning, Welcome, Why we are different, What you can expect (printed pp1 to 7), and the ink line.
* Stage B: Meet your buying journey, NSW buying process, The fundamentals, How to make an offer, Dealing with agents, vendors, private sellers.
* Stage C: Tools and tips for buyers, Buyer myth busters, Buyer power moves, the checklist.
* Stage D: Types of private treaty, Jargon and lingo, Auction specific.
* Stage E: Close, Contents menu, full regression, Drive backup.

Text added by the journey is listed in docs/added-lines.md. The creative brief is docs/creative-brief.md.

## Checks (tools/)

* `copycheck.py` every printed word carried; declared added lines are removed first, section by section, so they cannot mask a missing word.
* `jaudit.py` every beat at nine widths, 1920 to 320: text inside the page pad, below the header, above the foot row.
* `jintro.py` the intro at nine widths and under reduced motion.
* `jcontrast.py`, `jccontrast.py` contrast measured on real pixels with the text hidden, count above zero.
* `jink.py` the ink line: the maths, the written line following page progress, pencil everywhere until Exchange, clear of the foot row at nine widths, reduced motion.
* `jtoys.py` the two sets of three words light in print order with the matching definition; dots; chapter rail; at desktop and phone width.
