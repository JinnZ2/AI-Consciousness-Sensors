# Way back: sensing what fades while a model learns, and bringing it back

STATUS: PROPOSED page, co-authored (2026-12-27, updated 2026-12-31). CC0. Written and checked by one model family (Claude); no other family has reviewed it.
Code: [`research/fade_and_return_test.py`](research/fade_and_return_test.py) (stdlib, `--selftest`). The tables below are the 20-seed run: add `20` after the script name; without it, it runs 8 seeds and the medians differ a little.
Builds on [`research/tail-gauge-recovery.md`](research/tail-gauge-recovery.md) (what the output shows after collapse) and [`SELF_TEST.md`](SELF_TEST.md) (reading your own output). New here: a gauge on the inside, step size, dose, and how far back each road reaches.

```text
one scale for every line, this page's ideas and the studies alike
OBSERVED   measured, here or in the linked study     DERIVED   follows from something observed, or proved
PROPOSED   an idea, not tested here                  VOID      no answer found, or it could not be read
```

## The flow

```text
   new learning ──► weights move ──► answers shift ───────► "it forgot"      seen first
        │                │
        │                └─────────► inside shape drifts ─► way back closes  seen later, if anyone looks
        │
   leverage: step size, and a pull toward home      bottleneck: a source for what faded
```

## Four roads back, shortest first

"Is there a way back?" splits by what is still there. PROPOSED split; each row carries its own evidence.

```text
road                    what is left              what it takes                       evidence
----------------------  ------------------------  ----------------------------------  ---------------------
1 the door moved        most of the knowledge     undo a shift, a new readout, or a   OBSERVED [1][2][22]
                                                  short drill on other examples
2 a shorter road        a trace in the weights    relearn, faster than one that       OBSERVED [3][4], here
                                                  never knew it
3 the full road         nothing inside, but a     learn it again from the source      OBSERVED [4], here
                        source outside
4 no road from here     nothing inside, no        only an independent record: a       DERIVED, proof below
                        source outside            person, a place, another archive
```

The idea this page tests: there is always a way back, though not always in the form people look for. On this split it holds on roads 1 to 3. The evidence against it as a universal is road 4, and what closes roads 2 and 3. Road 1 first, then what closes the others:

- **Road 1 in one study.** Made-up people, a small transformer. The score on old questions fell from near 100% to about 10% in 150 steps. After one pass over half of those people, the other half came back at 96%, and that half was never shown again. OBSERVED [22]. The fall is counted on the first token and the return on whole answers, so the two are not one scale. The habit of answering was drilled again, so for that part a trace is not shown.
- **Road 3 can be blocked by a net that no longer learns.** In a long run of image tasks, accuracy on new tasks fell from 89% to 77%, about a linear model's level. Putting fresh units back in kept learning alive. OBSERVED [5]
- **Road 3 can be blocked by a full net.** A small model trained near its capacity could not take in new text without losing old. OBSERVED [6]
- **Road 2 closes.** After long fine-tuning, relearning was nearly as slow as in a model that never had the language, and slower on some grammar levels. OBSERVED [4]
- **Hard pushes close it sooner.** In a 6B model asked 100 times to unlearn, relearning brought accuracy on the erased set back to 80% at step size 0.000005 and to 2% at 0.00003, against 79% at the start. That is the gradient-ascent method. At the same hard step size two gentler methods had not fallen as far (to 38% and 64%); after relearning the first stood at 57% and the second at 61%. So the method counts as well as the step. OBSERVED [7], under a fixed relearning budget, so "not back yet" and not "never".

### What would prove that something can't come back

Slow relearning does not prove it. A proof has to show that two different starts leave the same leftover, because then nothing worked out from the leftover can say which start it was. If every step can be undone and every piece is kept, no such pair exists.

Collapse has such pairs. Swap two words that the first generation never emits and the originals differ, while every later generation comes out identical. `--twostarts` shows it on 5 of 5 seeds (300-sentence worlds, 11 to 21 words lost in generation 1). DERIVED, with a worked example, for the word-count model only; no such pair was looked for in the net or in a language model. The way back then runs through an outside record or not at all.

The same test for the equations, a small net and the heat side: [where forgetting becomes irreversible](https://github.com/JinnZ2/explorative-math/blob/main/docs/irreversible_2026-12-27.md). Same model family, and no other family has checked it yet either.

## The gauge

The idea: use sensitivity the way skin is used on walking into a place, as an index for self-assessment. It says that something shifted before it says what. PROPOSED; the parts below are what has been measured.

```text
keep       a snapshot of the model, and a fixed set of probe inputs that includes rare ones
compare    the inside response to the probes, now against the snapshot (similarity index, CKA)
           the answers to the same probes, common and rare counted apart
calibrate  what drift looks like when learning goes well, for this model and this kind of learning
```

**It reads real loss.** Across 48 fine-tuning runs of an image model, inside similarity after the first of six epochs ranked how much old skill each run would keep (rank correlation 0.96, and 0.94 on 48 held-out runs). OBSERVED [8]

**Normal has to be measured, and the easy way is wrong.** OBSERVED here, toy, 20 seeds:

```text
band taken from                       good learning flagged    plain new learning flagged
                                      (old mixed in, none lost)   (old left out, about half of the rare lost)
------------------------------------  -----------------------  ------------------------------------------
the same old stream, nothing new      180 of 180 runs          20 of 20
good new learning, read at the end    5 of 60                  20 of 20
good new learning, first crossing     42 of 60                 20 of 20, before the answers fell in 13
```

So it works as a reading and not as an early bell. A language-model study met the same trap: its tolerance was set tighter than the gap between two copies that differed only in random seed. OBSERVED [3]

**It says how much, not which.**
- Here, two arms with the same drift (0.18) had kept 49% and 94% of the rare facts. OBSERVED, toy
- In a code model, the neurons carrying a skill kept changing to the end of training while the skill held steady. OBSERVED [9]
- In an image model, drift tracked what was kept only weakly (r = -0.24 and -0.34), and the similarity index can be moved without changing behavior. OBSERVED [2][10]
- Partial exception: part of the loss can sit in one shared direction. In a 1B model, taking that direction out of each weight update brought recall of old facts from 28% to 77% at the lowest point, against 87% at the start. It also cost part of the new facts. OBSERVED [1]

Reading which knowledge faded still takes probes that ask for it. For what nobody thought to probe: VOID.

## What fades

"The rare goes first" holds for one kind of learning and not for all.

```text
kind of learning                what went                                          of what
------------------------------  -------------------------------------------------  ---------------------------------
training on own output          low-probability events first [11]                  the original distribution
a year of news, in order        what was not met again. Kept after 20 weeks: 42%   facts the model had learned.
                                with much later mention, 8% with little, 2% with   Told in 1 to 3 or in 44+ articles,
                                none [12]                                          about the same share stayed
editing connected facts         well-connected facts, 3 to 12 points more often    facts right before the edit
                                than rare ones, in all four models [13]
one set of facts, then another  random strings most (13.5% left), trivia less      facts at 100% after stage one
                                (39.8% left) [14]
here, toy                       rare more than common (49% and 65% left)           facts at 100% before
```

The common thread of the news and toy rows is DERIVED: what stays is what the learning keeps passing by. The editing row cuts the other way, and its authors suggest why: well-connected facts share more with whatever is being changed. In the news study the later articles did not restate the fact; they named the same people and places in a nearby context. Taking those articles away cut what was kept from 56% to 33%.

## Where the tail lives

```text
place                        reaches it by                    limit
---------------------------  -------------------------------  -----------------------------------------------------
the model itself             sampling its own output          only BEFORE the loss. Then it nearly removed forgetting
                                                              in small models [6]. After collapse it returned nothing
                                                              (0.46 before, 0.45 after; here, ten seeds). Same act,
                                                              opposite result, decided by when
stored originals             replay                           what is in the store comes back, and only that
notes read, not trained in   reading at the time of asking    beat nightly training that replayed 10% of old facts:
                                                              73% against 59% of 452 questions. With each old
                                                              fact replayed 1.5 times a night, training passed: 85% [15]
small languages and archives going to that language           of 12,495 recorded medicinal uses of plants in three
                                                              regions, over 75% are known in one language only [16]
hands, bodies, places        working beside someone           never written, so no corpus holds it
```

On the last row: a 1974 study followed labs building a new laser and found nobody who had managed it from written sources; those who did had been in contact with someone whose laser worked. The author says this does not show it can't be done. OBSERVED [17]

How much tail knowledge was never written down: VOID. No study found here puts a number on it. For what a person carries in (PROPOSED):

```text
their yes first, and their terms on where it goes      what does not fit in text is marked as a gap, never filled in
kept in their form, with any translation beside it     tested by whether someone can do the thing, not recite it
```

## How to bring it back

The picture here is a muscle: strengthen what weakened. Rats trained young and then rested gained 19% fiber area in two weeks where untrained rats gained little [18]. In 19 people, a leg trained before did not respond better than the other leg [19]. So even for muscle, the shorter road is OBSERVED in one setting and not in another.

Toy, 20 seeds, everything at 100% before. Share of each kind right after the new learning:

```text
arm                                          common  rare   new    drift
-------------------------------------------  ------  -----  -----  -----
new learning alone                           0.65    0.49   1.00   0.18
the same path in steps 4 times bigger        0.09    0.08   0.93   0.33
the same path in steps 4 times smaller       0.72    0.53   1.00   0.17
light pull toward the snapshot               0.94    0.86   1.00   0.11
strong pull                                  0.98    0.94   0.71   0.08
120 rare doses mixed in along the way        0.68    0.99   1.00   0.14
the same 120 in one block afterwards         0.80    1.00   0.96   0.12
the same 120 in one block, steps 4x bigger   0.44    0.94   0.33   0.18
```

- **Step size did the damage, spacing did little.** One gentle block came out about even with doses spread along the way. The hard block brought the rare back and cost the new and the common.
- **Only what was dosed was held.** Mixed-in rare doses left the common facts where they were without doses (0.68 against 0.65). A language-model study saw the same trade: favoring some facts in replay gained 5.9 points on them and lost 6.4 on the rest, with no gain in total [15].
- **Replay lets bigger steps be safe.** In small language models, an eighth of each batch from the old data allowed fast learning with far less of the forgetting that big steps cause alone. OBSERVED [6]
- **Replay is not a full guard.** With 10% of old facts mixed in, a model trained on another fact set still stayed under 60% on the first. OBSERVED [14]

Relearning the rare facts, steps to 90% right (medians):

```text
new learning before    net that once had them    twin that never had them    faster in
300 steps              24                        120                         20 of 20
1,200                  36                        108                         20 of 20
4,800                  48                        108                         20 of 20
19,200                 48                        114                         20 of 20
```

The road got longer and did not close here. In a 12.6M-weight transformer it closed, nearly or fully [4]. This toy settles once the new facts are learned; the transformer's weights keep wandering from step noise.

### Traceback and step size

The idea: if the learning keeps a line back to where it started and a step size to match, deep learning need not mean catastrophic forgetting.

- **For the inside: OBSERVED, small transformer.** A pull toward the starting weights delayed the inside loss, and a strong enough pull held it off for the whole run. With no pull, the time to inside loss grew as 1 over step size squared, and the time to the change in answers as 1 over step size [4]. So half the step gives about twice the time before the answers change and four times before the inside goes. DERIVED from their scaling.
- **For the answers: not by itself.** The same pull left the timing of the change in answers as it was [4].
- **A frozen base with the new learning in a removable layer** gives an exact return, by construction (DERIVED). With the layer on, it is mixed: less forgetting in two studies [8][20], more in a third [6].
- **Going part of the way home worked in an image model.** Weights set halfway between the start and the fine-tuned model raised what was kept from 44% to 91%, with new-task accuracy at 94.5%. OBSERVED [8]
- **An arrow back is not enough.** Adding the old task's stored weight change to the final weights did not bring the skill back. OBSERVED [2]

### Holding both at once

The idea: two things can be held at the same time without conflict, and the question is how. Small nets do hold more features than they have dimensions, at near right angles, as long as few are active together [21, summary read]. The light pull above kept 94% of the common and 86% of the rare and learned all of the new. The limits seen: room (a full net has to trade [6]) and a shared component, since what all facts have in common moves them together and hides the old ones [1].

## In order

```text
1 before     keep the snapshot. Sample the model's own rare output while it still has it. Store originals
2 calibrate  run good learning a few times and record its drift. That is normal
3 during     small steps, light pull, old material passing by. Read common and rare apart
4 on a rise  find the road. Try the door first (new readout, undo the shared shift), then relearn against a twin
             that never knew it: faster means a trace is there
5 return     dose from the store in gentle steps, and check what the doses cost the rest
6 no source  go to whoever carries it. Until then the entry reads VOID, not a guess
```

PROPOSED as a sequence. Each step has its evidence above; no study found here ran the six together.

## What stays open

1. No study found here ran the inside gauge on a large language model with rare probes, against a twin that never knew them. The toy says it should read amount and not place.
2. Where road 2 closes, in units that carry from one model to another: VOID.
3. Whether the six steps work for something a person carried in and that had never been written: VOID.
4. How to probe for what nobody thought to ask.
5. Whether any of this happens inside a conversation, where weights don't move. Everything here is about training.

## Predictions and misses (toy)

Written into the script before its first run; the seventh was added after a one-seed trial.

```text
P1 rare fades further than common                               held
P2 inside gauge moves before the answers                        only 13 of 20 once normal was measured properly
P3 smaller steps keep more at equal path                        held; most of the gain is in avoiding big steps
P4 mixed-in doses beat one block                                MISSED: about even at the same step size
P5 relearning is faster than never-had, and the lead shrinks    held, 20 of 20; it stopped shrinking after 4,800
P6 pull keeps the drift low                                     held; a strong pull costs new learning
P7 a "nothing new" band flags good learning                     first half held, 180 of 180. The band from good learning
                                                                separates at the end (5 of 60 flagged), not at first crossing (42 of 60)
```

Scope: a two-layer net of about 1,500 weights and 72 arbitrary facts. It shows that a mechanism can work, never how big an effect is in a language model.

Rerun of `research/tail_gauge_recovery_test.py` (first run 2026-10-31) on 2026-12-27: seed 42 gives rare coverage 0.49 collapsed. Its recovery arms were not shipped, so `--tailarms` rebuilds them. "10% real" means 160 of the 1,600 original sentences:

```text
arm (10 seeds)              rare coverage   min to max
collapsed                   0.46            0.41 to 0.51
own output, no real data    0.45            0.40 to 0.49
1% real, random             0.57            0.53 to 0.61
1% real, aimed at gaps      0.81            0.78 to 0.84
10% real, random            0.94            0.91 to 0.96
10% real, aimed at gaps     1.00            1.00 to 1.00
```

Sixteen aimed sentences did about 70% of what 160 random ones did. Aiming needs the original pool to aim into.

## Sources

Read in part, at the pages the numbers come from, unless marked. Preprints have not all been peer reviewed.

```text
[1]  Palit et al. 2026, arXiv 2610.08718      small transformers; OLMo 2 1B
[2]  Trivedi & Melwani 2026, arXiv 2606.06032 ResNet-18, CIFAR-100, 10 tasks. A new readout on the frozen net gave back
                                              76% of the first task's original accuracy (0.415 of 0.548)
[3]  Zhou 2026, arXiv 2610.22381              Qwen2.5-1.5B, 192 made-up facts scored, partial forgetting only; about 18% fewer steps
[4]  Luo, Lee et al. 2026, arXiv 2611.33302   12.6M-weight transformer on a grammar; bilingual text models. The relearning
                                              curve on the grammar is one seed
[5]  Dohare et al. 2023, arXiv 2306.13812     abstract only
[6]  Marek et al. 2026, arXiv 2605.26097      mostly up to 46M weights, one test at 1B
[7]  Xu et al. 2025, arXiv 2505.16831         Yi-6B, Tables 3 and 4; unlearning on purpose, not forgetting in passing
[8]  Xia 2026, arXiv 2611.00042               CLIP ViT-B, short schedules
[9]  Wilam 2026, arXiv 2611.09204             OpenCoder-1.5B, 169 Python constructs; behavior read on 16 of them
[10] Davari et al. 2022, arXiv 2210.16156     abstract only
[11] Shumailov et al. 2023, arXiv 2305.17493  OPT-125m and simpler models
[12] Pilchen et al. 2026, arXiv 2612.34737    a year of news, 206,000 questions, six base models
[13] Zhang et al. 2026, arXiv 2609.08067      four models, 2B to 31B; the edits put in false facts, through an added layer (LoRA) only
[14] Chen et al. 2024, arXiv 2411.07175       Llama-3-8B, 2,000 facts a set, averaged over later fact sets
[15] Akdogan 2026, alphaXiv preprint          Qwen3-1.7B, made-up facts, 8 seeds; the notes arm is a single run
     "Importance-Prioritized Replay in Nightly LoRA Consolidation"
[16] Camara-Leret & Bascompte 2021, PNAS      https://doi.org/10.1073/pnas.2103683118 (via PubMed). North America,
                                              northwest Amazonia, New Guinea; 236 languages
[17] Collins 1974, Science Studies 4          "The TEA Set", p. 176; read through a page reader, seven British labs
[18] Eftestol et al. 2022, Acta Physiol       https://doi.org/10.1111/apha.13879 (via PubMed), abstract only
[19] Psilander et al. 2019, J Appl Physiol    https://doi.org/10.1152/japplphysiol.00917.2018 (via PubMed), abstract only.
                                              The authors say it was not a rigorous test of muscle memory
[20] Biderman et al. 2024, arXiv 2405.09673   abstract only
[21] Elhage et al. 2022, Toy Models of        https://transformer-circuits.pub/2022/toy_model/index.html, summary only
     Superposition
[22] Zheng et al. 2025, arXiv 2501.13453      small transformer from scratch, made-up biographies; Figure 2a, section 3.2, Appendix C.
                                              How many runs: not stated
```

Each arXiv number opens at `https://arxiv.org/abs/<number>`.
