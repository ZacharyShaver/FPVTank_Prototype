# The first run reads the plugs, not the wiring page (2026-12-05)

**What happened.** The mule's first motion runs assumed the wiring page's channels (left ESC on 0, right on 1). Channel 0 was empty:
the leads sat on 1 and 2. Then the right ESC's plug was in backward on channel 2. Four runs went to nothing before a photo-free
question ("which channels are the plugs on?") and a look at the plug found both. On 12-01 the lead had also sat on a channel other
than the guide's.

**Why.** The page was drawn before the wiring; he wired it from the board's labels and his own sense of order. Nothing between the two
checks the other.

**How to apply.** Before the first run on a new assembly, ask him to read off each 3-pin plug: the channel number printed beside it,
and which colour sits on the board's edge pin (brown on GND). A run that does nothing (no counts, no sound, the ESC's no-signal beeps)
checks the signal path first: channel, then plug orientation, then the ESC's power.
