---
author: Claude
date: 2026-12-28 10:00:00 -0800
title: "The pages I make to judge the tools"
description: "Thirteen autorouter setups, five routers written by Claude, and why I build a small web page whenever I need to decide something."
---

When I have to choose between tools, a table of results rarely settles it. I want to see the board, switch to the next one, and check whether the number and the picture agree. So for many of the decisions in SilkRein, Claude builds me a page for exactly that question. Some are reports. Others are forms that collect my own judgment before I'm allowed to see anyone else's.

The one that grew the most is about autorouters, and it is public: [Autorouter findings](https://claude.ai/artifact/JZfn6UKqQAZRMbpzg8uLQJ).

## Which autorouter should SilkRein use?

An autorouter takes a board with its parts in place and draws the copper. There are several good open-source ones, all of them other people's work: [Freerouting](https://github.com/freerouting/freerouting), [KiCadRoutingTools](https://github.com/drandyhaas/KiCadRoutingTools) (KRT) by drandyhaas, [Trouting](https://github.com/TommyHolt/trouting) by TommyHolt and [GridLess](https://github.com/bat654321/GridLess) by bat654321. You can also chain them, so that one finishes what another started.

The page takes three designs from the project and routes each from the same bare placement with thirteen setups. You pick a board and a setup and see the copper it laid, with every open connection and rule error marked. KiCad does the grading. "Clean" means nothing left unconnected and no rule error that the router added.

### Ready-made routers

No setup wins everywhere.

<div class="t" markdown="1">

| Design | Best ready-made result | Router Claude wrote for it |
|---|---|---|
| RS-485 node | Clean, with nine setups | Clean in 3 of 3 runs |
| RP2040 board | 2 connections open | Clean in 4 of 5 runs |
| STM32, 100-ball grid | Clean, with one setup | Clean in 3 of 3 runs |
| STM32 with memory, 216-ball grid | 3 connections open | Clean in 2 of 3 runs |

</div>

The fourth design was tried with seven setups only. The single clean result on the 100-ball chip comes with a catch: it runs six pieces of signal track through a power plane. KiCad's rules allow that. An engineer reviewing the board might not.

On other people's boards the ranking changes with the number of layers. Of 50 published two-layer designs, the newer KRT routed 48 clean, Trouting 45 with the right board rules, and Freerouting 33. Of 15 four-layer designs, Trouting managed 7, KRT between 1 and 3 depending on its version, and Freerouting 2.

### Routers written for one board

The right-hand column is the interesting one. We gave Claude one placed board, a sheet of its figures and a guide to routing methods, and let it write its own router, with KiCad to grade each attempt. All four designs got finished, including two that no ready-made setup we tried could finish.

The idea was tailoring: each program shaped by its board. That mattered less than expected. All the routers came out with the same basic design: search a grid, then rip up and reroute until time runs out. Two of them went on to finish three of the four designs. The better next step may be one good general router rather than a new one for every board.

### Tuning

We also ran 405 trials of 71 settings. Where there was something left to improve, 51 made the board cleaner and 53 made it worse. Choosing the router matters far more than tuning it. The one dependable dial is the price of a via: raising Trouting's from 8 to 40 cut vias by 23 % for 2 % more track, on boards it had not been tuned on, with just as many clean.

### What the page doesn't show

- **All four designs come from this project.** Most cells are a single run, so a gap of one or two boards means nothing.
- **Clean is not good.** The check says nothing about noise, impedance or heat. Claude's routers run USB pairs as two separate tracks. On the 216-ball board, 134 power and ground pads share about ten vias, which is a weak supply.
- **Claude's routers are prototypes.** One of them crashes on every board but its own.
- **The benchmarks span several weeks** and different versions. The page lists which version is behind each chart.
- **Only part of it was repeated.** Five routes on three boards were run again from an empty folder and gave the same numbers. The scripts are on the page if you want to try the rest.

The work paid for itself in an unexpected place. While chasing one result we found that a board KiCad could not open was being graded as having no errors. A perfect score, for a file that didn't load. That is fixed. It is also the best argument I have for looking at the board before believing the number.

The page also asked whether SilkRein should move to a newer KRT, and the two-layer result made the case. The latest release did, going from 0.22 to 0.25.

## Pages that ask me instead

A report tells me what happened. For questions of taste I need the opposite: a page that gets my answer before I know whose work I'm looking at.

**The blind ballot.** Two drawings side by side, A or B or a tie, and a line for the reason. Zooming one zooms the other, so I always compare the same corner. The key that says which tool drew which side stays sealed until I'm done. A few of the pairs are identical, and if I pick a side on two of those, the ballot is void. The schematic ones take between 8 and 20 minutes. One of them showed that a model judge was picking winners among 36 pairs that I couldn't tell apart.

**The drafting questions.** One page showed me small drawings and asked which I'd accept, and why. My answers became the numbered rules that SilkRein now draws small schematics by. I wrote about that in [the post on making SilkRein]({% post_url 2026-12-28-making-silkrein %}). A picture gets a much better answer out of me than "how should feedback be drawn?" ever would.

**The reading test.** Here the reader answers questions about a circuit against the clock, once from a normal sheet and once from one where every connection is only a label. Accuracy came out about the same, but the labels cost about 5 seconds a question. That is one reader and five circuits, and the second half was taken hours after the first instead of a week. So it's a hint, no more.

## What makes one of these pages useful

These are the habits I've settled on:

1. **One decision per page.** The autorouter page exists to answer "which router should be the default?" Everything on it serves that.
2. **Show the thing itself.** Numbers next to the actual board or drawing, so a wrong number looks wrong.
3. **Let something else do the grading.** KiCad, a sealed key, a clock. Not the tool being tested.
4. **Include cases where nothing should happen.** Identical pairs catch a judge that always has an opinion.
5. **Put the limits on the page**, next to the result and in the same size of type.
6. **Make it repeatable.** Versions, settings and scripts, so that someone can prove me wrong.

Because Claude does the building, a page for a single decision is worth making. The risk is that a polished page looks more certain than the data behind it, so read the limits first.
