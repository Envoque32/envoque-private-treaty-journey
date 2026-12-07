# The Private Treaty Guide: the journey

The Ènvoque Private Treaty Guide as a full-width scrolling journey. Stage 2 of 2 (the print replica is a separate repo, envoque-private-treaty-guide). Sibling of envoque-auction-journey: same engine and checks.

Concept: move quietly, strike with purpose. Pencil to ink: one thin line along the bottom starts as a light dashed pencil line, firms as the chapters prepare you, and turns to solid ink at Exchange.

Built in stages A to E, each verified and pushed before the next.

* Stage A (live): intro, The meaning, Welcome, Why we are different, What you can expect (printed pp1 to 7), and the ink line.
* Stage B (live): Meet your buying journey (five steps, Pro Tip 1), NSW buying process (ten-stop rail; the line turns to ink at Exchange), The fundamentals (readiness bar), How to make an offer (the offer letter), Dealing with agents, vendors, private sellers (three cards), with pro tips 1 to 5 (printed pp8 to 15).
* Stage C (live): Tools and tips for buyers, Buyer myth busters (eight flip cards), Buyer power moves (ten squares) and the tickable Buyer's checklist made from the ten printed move headings (printed pp16 to 21).
* Stage D (live): Types of private treaty (five types, each with its pro tip, moved through by scroll or icon), Jargon and lingo (a lookup of the forty printed terms with search and first-letter filter), printed pp22 to 27.
* Stage E (this release, complete): the close (printed p28), the printed contents page as a Contents menu (the chapter navigation on phones), and a full regression at every width. All 15 PDF pages are now carried.

Text added by the journey is listed in docs/added-lines.md. The creative brief is docs/creative-brief.md.

## Checks (tools/)

* `copycheck.py` every printed word carried; declared added lines are removed first, section by section, so they cannot mask a missing word.
* `jaudit.py` every beat at nine widths, 1920 to 320: text inside the page pad, below the header, above the foot row.
* `jintro.py` the intro at nine widths and under reduced motion.
* `jcontrast.py`, `jccontrast.py` contrast measured on real pixels with the text hidden, count above zero.
* `jink.py` the ink line: the maths, the written line following page progress, pencil until Exchange and ink after it, clear of the foot row at nine widths, reduced motion.
* `jtoys.py` the two sets of three words light in print order with the matching definition; dots; chapter rail; at desktop and phone width.
* `jtoysB.py` Stage B interactive pieces: five-step path and tip drawer, ten-stop rail, the ink turning at Exchange and staying ink, readiness bar, offer letter, card deck, at desktop and phone widths.
* `jchap.py`, `jdot.py`, `jdeck.py` layout of the five-step chapter with the tip open, the point of light touching no text, and the card deck with each card open, at nine widths.
* `jtoysC.py` Stage C interactive pieces: eight myth cards, the ten squares, the checklist (ticks, ring, keyboard, nothing stored), at five widths.
* `jtoysD.py` Stage D interactive pieces: the five sale types and their icon strip, the lookup (search and letters against the printed term data), lookup layout at five widths.
* `jnav.py` navigation: the Contents menu (fourteen entries each land on their chapter; Esc, cross, Tab trap, focus return), the chapter rail including clicks fired together, End, Home and PageDown, deep links, Tab order never reaching an invisible control, the closing link, header fit at nine widths, menu layout and contrast at five widths; `--header` measures header text contrast at every beat.
