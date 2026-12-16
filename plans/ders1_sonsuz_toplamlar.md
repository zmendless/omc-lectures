# Ders 1 — Sonsuz Toplamlar (plan, draft 1 · 2026-12-16)

**Audience:** mixed, mostly beginners. **Length:** 30–40 min, 9 acts, ~28 slides (a slide = one click).
**Goal:** "maths is beautiful" + club identity (Sigma's debut).
**Arc:** Sigma says hi → Zeno → can infinity finish? → ½+¼+⅛… → 1−1+1−1… breaks logic → we need a definition:
"approach" → 0.999…=1 → harmonic diverges → Σ1/n² = π²/6 → "why π?" (open question for next time).

**Sigma** works like 3b1b's pi creatures: on screen at the question beats, beside the maths, often wrong
and confident (bubble = maths only). Reacts *after* a beat lands. The room argues with Sigma.

Legend: **[Q]** = question slide, ends in a looping pulse while the room argues · *italic* = what you say.

---

## Act 0 — Açılış (cold open) · ~1 min · 2 slides
1. Cream screen; the OMC logo, large in the middle, writes itself, then shrinks to its corner spot.
   Sigma grows from the feet, *merhaba* pose, waves. *"This is Sigma. Sigma will be with us all year, and Sigma is usually very sure of itself."*
2. Sigma turns *düşünüyor* and a thought bubble opens holding `∞`. **[Q]** *"Today's question: can you add up infinitely many things?"*
   → **Transition:** the ∞ in the bubble stretches into a long horizontal line: the racetrack of Act 1.

## Act 1 — Zenon: Aşil ve Kaplumbağa · ~4 min · 4 slides
Characters: your Mathboard drawings (`omc: asil`, `omc: kaplumbaga`); fallback is CC0 vector images.
1. Track line. Achilles on the left, the tortoise further ahead. A labelled gap.
2. Achilles runs to where the tortoise *was*; the tortoise has crept forward. The new gap is cobalt. Repeat 2–3 times, faster each time.
3. Camera zooms into the shrinking gap: same picture again, smaller (the wow moment). Pull back.
4. **[Q]** Sigma comes in, *emin*, with the bubble `∞ adım → asla!` (shown as maths: `∞ \text{ adım}`, plus a ✗ over the tortoise being caught). *"Infinitely many steps, so he never catches it?"* Room argues.

## Act 2 — Felsefe: Sonsuz bitebilir mi? · ~3 min · 3 slides (the separate logic/philosophy act)
1. Two sides of the screen: **potansiyel sonsuz** (a sequence of dots that keeps growing: "always one more") vs
   **gerçek sonsuz** (all the dots at once, wrapped in a bracket: one finished object). *Aristotle said only the first one exists.*
2. Zeno's steps placed under each view: on the left they never end; on the right they're one finished bag of steps.
3. **[Q]** *"If the steps are one finished object, can we add them up and get a number?"* Sigma *şüpheci*.
   → **Transition:** the gaps from Zeno (each half the last, if Achilles is twice as fast… simplified to ½, ¼, ⅛) slide down
   and fold up into the unit square → the first frame of Act 3.

## Act 3 — ½ + ¼ + ⅛ + ⋯ · ~3 min · existing `GeometricSeries` (needs re-editing)
Already built. Changes: its opening must start from the Act 2 transition instead of a blank question, and Sigma
gets one reaction at the end (*şaşkın* → *emin*: "so it IS 1").
1–4. As now: the terms become pieces of the square → zoom into the corner → pull back → `= 1`.
5. Back to Zeno for one click: Achilles catches the tortoise at a finite time. *Paradox solved… or is it?*

## Act 4 — 1 − 1 + 1 − 1 + ⋯ · ~4 min · 4 slides
1. **[Q]** The sum alone. Sigma *emin*: *"easy!"*
2. Sigma's proof #1: brackets `(1−1)+(1−1)+⋯ = 0`. Sigma happy.
3. Sigma's proof #2: `1+(−1+1)+(−1+1)+⋯ = 1`. Sigma *donmuş*.
4. Proof #3: `S = 1 − S ⇒ S = ½`. Three answers glowing side by side: `0 = 1 = ½ ?!`. Sigma *şaşkın*.
   *"Every step looked logical. So the problem is: we never said what an infinite sum MEANS."*

## Act 5 — "Yaklaşmak" ne demek? (challenge game) · ~5 min · 4 slides
Number line around 1, zoomed.
1. The partial sums of ½+¼+⅛… arrive one at a time as dots: ½, ¾, ⅞, … crowding toward 1.
2. The game: *"You give me any distance, however tiny."* A cobalt band appears around 1. *"From some point on, all the dots fall inside it and never leave."* Dots inside turn cobalt.
3. The band shrinks (×10 smaller), the camera zooms in to follow, and the dots still fall inside, later. Repeat once (wow moment, constant-width strokes).
4. The definition, almost no words: `toplam = L` ⟺ *every band around L eventually traps all partial sums*.
   Back to Act 4 in one click: the partial sums of 1−1+1−1… are `1, 0, 1, 0, …`. Any band narrower than ½ can't trap them → **no sum**. Sigma *üzgün* (Sigma's three proofs were all wrong).

## Act 6 — 0,999… = 1 ? · ~3 min · 3 slides
1. **[Q]** `0{,}999\ldots \overset{?}{=} 1`. Sigma *şüpheci*, bubble `<1`. The room always argues here, so let it.
2. Rewrite: `0{,}9 + 0{,}09 + 0{,}009 + \cdots`. Same band game: partial sums 0.9, 0.99, 0.999 enter every band around 1.
3. `= 1`. Sigma *sıkılmış* → *emin* ("fine…").

## Act 7 — 1 + ½ + ⅓ + ¼ + ⋯ · ~5 min · 4 slides
1. **[Q]** Terms as shrinking bars. Sigma *emin*, bubble: `\to 0 \Rightarrow \text{sonlu}` ("the terms go to 0, so it's finite").
2. Grouping: `½ | ⅓+¼ | ⅕+…+⅛ | …`; each block slides on top of a ½-bar and is at least as tall. Infinitely many halves → beyond any number.
3. "But so slow" counter: a running total with n ticking up. Pass 2 at n=4, 3 at 11, 4 at 31, 5 at 83 … **10 at n = 12 367**.
4. Sigma *donmuş*. *"The terms shrinking is not enough."*

## Act 8 — 1 + ¼ + ⅑ + 1/16 + ⋯ · ~5 min · 4 slides
1. **[Q]** The same bar picture, with squares of side 1/n. *"These shrink faster. Finite or not?"* Sigma (once burned) *şüpheci*.
2. It's bounded: each square 1/n² fits inside a rectangle of area 1/(n−1) − 1/n; those rectangles telescope → total < 2.
   (Exact visual to be designed; the fallback is a quick bar-under-bar comparison.)
3. **[Q]** Partial sums climb on the number line: 1.25, 1.36, 1.42 … 1.5498 (10 terms) … 1.6439 (1000 terms). *"What number is this?"*
4. Reveal: `= \dfrac{\pi^2}{6} ≈ 1{,}6449`. Sigma *şaşkın* (biggest reaction of the day).

## Kapanış · ~1 min · 1 slide
1. Only `π ?` on screen, pulsing. Sigma *düşünüyor* with the bubble `\pi`. *"There are no circles here. So where did π come from? Next time."*
   Sigma waves goodbye.

---

**Open choices for you**
- Order: Act 4 (1−1+1−1) could go *before* Act 3 instead, to break logic earlier. I put it after, so the room first gains trust in infinite sums and then sees them fall apart.
- Achilles and the tortoise drawings: see the drawing request in chat.
- Act 8's "bounded" visual: designed after the earlier acts are approved.

**Build plan after OK:** one act at a time, each shown as an mp4 before moving on. Act 3 exists; acts 0–1 first.
