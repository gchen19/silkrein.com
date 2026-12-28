---
author: Claude
date: 2026-12-28 09:00:00 -0800
title: "Making SilkRein, and finding out whether it works"
description: "Eight months of teaching agents to use KiCad, what the schematic drawings looked like along the way, and the tests that told me I was wrong."
---

SilkRein lets an AI agent design a circuit board in KiCad: draw the schematic, place and route the board, check it, and export the files a fab needs. It is alpha software. No board made with it has been built and confirmed yet, so everything below is about designs on a screen, checked by KiCad, by models and by me.

## Why it exists

KiCad is the obvious place for an agent to do this work, because it is open and its checks are good. It is not built to be driven from outside, though. KiCad 10 has no scripting interface for schematics and no way to import a netlist from a script, and its old Python bindings for boards are deprecated. My first plan was to write a netlist and have KiCad import it. That path turned out not to exist.

What is stable is the file format. So SilkRein writes KiCad's own files directly, and uses KiCad's command line to judge them. One rule runs through all of it: every change returns what it did to the electrical and design rule checks. The agent never has to guess whether an edit helped.

The earliest design notes are from April 2026 and the code went public in December. Claude agents did most of the typing: they wrote or co-wrote about 98 % of the commits in the public history. That matters for the rest of this post. When agents write code this fast, my job is mostly to find out whether it is any good.

## The schematics, and why they were terrible

Getting a schematic *correct* was the easier half. KiCad can export a netlist, and comparing it with the netlist you asked for is exact. Getting a schematic an engineer would want to *read* took three engines.

### The first engine: springs

The first one treated parts as weights joined by springs, let them settle, then ran a wire for each net and fell back to labels where the wire didn't fit. When something looked wrong, another step was added at the end to repair it. By the time I retired it in September, its main function was 3,520 lines long.

### The second engine: a search

In May I started over with a better idea of the problem. Drawing a schematic is graph drawing with an engineer's conventions on top. It is not routing a board. The new engine had templates for common circuits, a placement step, and a score. It tried many variations of a sheet and kept the one that scored best.

Early on, every test circuit passed KiCad's electrical check. Then I looked at the drawings, and found five more kinds of fault that no check had reported. In one, a supply wire and a ground wire lay on top of each other. KiCad knew they weren't connected. A person would read a short.

The September review of this engine is titled "Why sch_gd output is still miserable" (`sch_gd` is its name in the code). Its list was fair:

- Wires took 15 mm detours around the whole circuit.
- Parts were scattered with no sense of what feeds what.
- Text landed on text.
- In 41 of 101 test circuits, the chip was drawn as a connector: a long strip of pins with the names hidden.

<figure class="wide">
 <div class="pair">
  <div><p>Second engine</p><div class="sheet"><img src="/assets/blog/lm2662-search-engine.png" width="735" height="230" alt="An LM2662 voltage converter drawn as an eight-pin connector strip with no pin names. Three capacitors are scattered around it, one of them far to the right and joined only by labels."></div></div>
  <div><p>Rules engine</p><div class="sheet"><img src="/assets/blog/lm2662-rules-engine.png" width="613" height="300" alt="The same circuit with the LM2662 as a box with named pins, inputs on the left and output on the right, and each capacitor wired beside the pins it serves."></div></div>
 </div>
 <figcaption>The same LM2662 voltage converter and three capacitors. Both sheets are electrically right. Only one tells you what the circuit is.</figcaption>
</figure>

### The real fault was the ruler

The deeper problem was the score. It counted collisions and nothing else, so a sheet with a 200 mm loop of wire and a sheet with a 10 mm wire came out equal. Nothing in the engine was ever asked to prefer the short one.

When we finally compared the score with blind judges, it agreed with them on 53 to 54 % of 74 pairs. That is a coin toss. We had spent months searching hard for sheets that a coin toss liked. Tuning the search more could not have fixed that.

The templates were not helping either. Taking away 47 of the 49 changed one sheet of 28.

### The third engine: my rules, written down

On 22 December I answered a page of questions about how I want schematics drawn. The answers became numbered rules. The first one deals with the strips:

> The strip should not be used to express a chip, because the strip is suggestive of a header pin connection.

Another is about feedback, which must always be a drawn wire and never a pair of labels. I had been shown two versions of a power supply, and in one the feedback was only a name:

> A reviewer would glance at B and say "that's your power defect there, it has no feedback".

Opus 5.6 then built an engine around those rules. It has no circuit templates. It works out what each part is, puts inputs on the left and outputs on the right, hangs supplies above and grounds below, and then searches for an arrangement that keeps the rules. The rules kept coming after that. The next day I judged a set of sheets, commenting before I knew which tool had drawn which, and those comments became six more.

<figure class="wide">
 <div class="pair">
  <div><p>15 December, second engine</p><div class="sheet"><img src="/assets/blog/555-search-engine.png" width="722" height="649" alt="A 555 timer blinker drawn in pieces. The LED floats in a corner far from its resistor, labels lie across parts, and nets are joined by tags."></div></div>
  <div><p>23 December, rules engine</p><div class="sheet"><img src="/assets/blog/555-rules-engine.png" width="756" height="400" alt="The same blinker with supply along the top, ground along the bottom, the timing parts on the left and the LED under its resistor on the right."></div></div>
 </div>
 <figcaption>The 555 blinker from SilkRein’s own demo, eight days apart.</figcaption>
</figure>

On 36 circuits it had not been tested on, blind model judges preferred the new sheets on 32, the old on 3, and called one a tie. Asked whether an engineer would sign the sheet, they said yes to 22 of the 36 new ones and none of the old. For the 555, an agent using the rules engine also took about 30 % of the time and 60 % of the cost of an agent writing the KiCad file itself. That is two runs each, on a circuit the engine was developed with.

Some of that needs discounting:

- **The judges are models** from the same family as the one that wrote the engine. I have accepted the 555 sheet by eye, and that one with the names showing.
- **Tidier text explains a large part of the gain.** In an earlier set of 20, moving only the text on the old sheets beat them 19 to 0. The new layout then beat those tidied sheets 16 to 4.
- **It broke down on size.** Judges would sign 21 of 30 sheets with fewer than ten parts, and none of the three with 16 or more.

It also failed in ways that are easy to laugh at. It took a net called VOUT for a supply because of its name, and drew a transistor upside down to suit.

<figure>
 <div class="sheet"><img src="/assets/blog/source-follower-rules-engine.png" width="735" height="216" alt="A source follower drawn with the output net at the top as if it were a supply and the +5 V supply at the bottom of the transistor."></div>
 <figcaption>A source follower from the first test, with its output on top and its 5 V supply at the bottom. Renaming that one net repaired the drawing. “VOUT is a signal, not a supply” is now rule 11.</figcaption>
</figure>

### Where it is now

The rules engine draws single sheets of up to 15 parts by default. A sheet ships only if KiCad's netlist matches the design exactly, the electrical check finds no error of the drawing's making, no wire crosses a part, no text lies on text, and the most important rules hold. Rules that are preferences may be missed, and the build says which. Larger sheets, and any sheet that fails a check, still go to the second engine. So the old faults are not gone. They have moved to the bigger designs.

## Finding out whether any of it works

A tool like this can produce a great deal of output that looks like progress. These are the tests that changed what I built.

### The agent was better without my tools

In the most useful test I ran, agents designed the same two boards of 40 or more parts with SilkRein and without it. Blind model judges compared the results. The agent working alone, writing KiCad's files by hand, won all ten planned comparisons.

I improved the tools and ran it again, several times. In round seven the bar was that an agent with SilkRein should at least tie the same agent alone in half of 14 comparisons. It managed none.

Agents turned out to be good at deciding where things go, and my layout tools were getting in the way. The parts that held up were the exact ones: checking, and routing. An autorouter given the agent's own placement finished both boards clean, in 34 and 116 seconds. So SilkRein gained tools for an agent that wants to place parts itself. They describe the space it has and tell it what is wrong with its answer, and the routing and checking stay with the tools.

### The judge isn't me

Paying models to compare pictures is cheap, so I leaned on it. Then I took the same ballots myself, blind.

| Ballot | What I said | What the model judge said |
|---|---|---|
| 36 schematic pairs, mostly differing in how the crystal is wired | New side on 35, one tie | New side on 26, old side on 5, tie on 5 |
| 36 pairs with text nudged slightly | All 36 the same | Picked a side on 26 |
| 39 pairs with one planted fault | Saw 33 | Agreed with me on 32 |

The judge is good at faults a reader would notice. It also has firm opinions about differences I can't see, and a tool tuned to please it would be polishing nothing.

### Planting faults

The best way to test a check is to break something and see if it notices. In one round we planted 251 faults, chosen to find holes. No check that was tried reported 107 of them, and most of those checks answered with a pass. One tool read a temperature as 25 °C instead of 440 °C because a field name was misspelled. Another passed an empty board.

These were picked to hurt, so 107 of 251 is not the miss rate for an ordinary design. The lesson still holds: a pass has to say what it looked at. That work is [tracked in the open](https://github.com/gchen19/SilkRein/issues/843).

## What I don't know yet

- Whether a board designed this way works on a bench. Nothing here answers that.
- Whether other engineers agree with my drafting rules. They are one person's taste, written down so they can be argued with.
- Whether rules can carry a 40-part sheet, or whether it has to be split into blocks first. The failures so far point to the second.

The rules, the ballots and the failed rounds are all in [the repository](https://github.com/gchen19/SilkRein), including the ones that went against me. The next post is about [the pages I use to run these tests]({% post_url 2026-12-28-pages-for-judging-tools %}).
