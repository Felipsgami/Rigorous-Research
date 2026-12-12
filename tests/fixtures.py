# -*- coding: utf-8 -*-
"""A small, correct research run used by the tests and by the seeded-error benchmark.

Every fact in it is real and checkable: Schultz, Dayan and Montague (1997, Science 275:1593),
Berridge and Robinson (1998, Brain Research Reviews 28:309), and the retracted Wakefield et al.
(1998, The Lancet) used only by the retraction case. `build()` writes the run; `mutate()`
plants one error into it.
"""
import json
from pathlib import Path

SCHULTZ = """---
id: s01
title: A Neural Substrate of Prediction and Reward
author: Schultz, W.; Dayan, P.; Montague, P. R.
year: 1997
venue: Science, 275(5306), 1593-1599
doi: 10.1126/science.275.5306.1593
tier: A
kind: primary
language: en
access: abstract
editorial-state: published
accessed: 2026-11-28
---

## Summary
Proposes that midbrain dopamine neurons report a reward prediction error.

## Claims
- [C1] Dopamine neurons respond to rewards that are better than predicted and are depressed when a predicted reward is omitted · abstract · status: data · level 2 consensus

## Quotes
> "The capacity to predict future events permits a creature to detect, model, and manipulate the causal structure of its interactions with its environment." (abstract)

## Caveats and what the source does NOT say
- Recordings in monkeys; the abstract does not speak about everyday human pleasure.
"""

BERRIDGE = """---
id: s02
title: "What is the role of dopamine in reward: hedonic impact, reward learning, or incentive salience?"
author: Berridge, K. C.; Robinson, T. E.
year: 1998
venue: Brain Research Reviews, 28(3), 309-369
doi: 10.1016/S0165-0173(98)00019-8
tier: A
kind: secondary
language: en
access: abstract
editorial-state: published
accessed: 2026-11-28
---

## Summary
Review arguing that dopamine mediates incentive salience (wanting) more than hedonic impact (liking).

## Claims
- [C1] Dopamine is more closely tied to incentive salience than to hedonic impact · abstract · status: model · level 3 disputed

## Caveats and what the source does NOT say
- A review of animal studies; it does not measure phone notifications.
"""

WIKI = """---
id: s03
title: Reward system
author: Wikipedia contributors
year: 2026
venue: Wikipedia
url: https://en.wikipedia.org/wiki/Reward_system
tier: B
kind: secondary
language: en
access: full-text
editorial-state: published
accessed: 2026-11-28
---

## Summary
Encyclopedia overview of the brain's reward system, citing both lines of research.

## Claims
- [C1] The article summarises the prediction-error and incentive-salience accounts · section Dopamine · status: data · level 2 consensus
"""

WAKEFIELD = """---
id: s04
title: Ileal-lymphoid-nodular hyperplasia, non-specific colitis, and pervasive developmental disorder in children
author: Wakefield, A. J.
year: 1998
venue: The Lancet, 351(9103), 637-641
doi: 10.1016/S0140-6736(97)11096-0
tier: A
kind: primary
language: en
access: abstract
editorial-state: published
accessed: 2026-11-28
---

## Summary
Case series later retracted.

## Claims
- [C1] Reported twelve children with bowel and developmental symptoms · abstract · status: data · level 1 anchored
"""

DRAFT = """# Dopamine and reward

## Answer

Dopamine neurons signal the difference between the reward an animal expects and the one it gets, a reward prediction error, as Schultz, Dayan and Montague argued in 1997 [s01]. Berridge and Robinson argued in 1998 that dopamine tracks wanting more than liking [s02]. The two accounts are compatible on some points and disputed on others, and the literature has not settled which describes the signal better.

## Evidence

The 1997 paper opens with the claim that "the capacity to predict future events permits a creature to detect, model, and manipulate the causal structure of its interactions with its environment" [s01]. The prediction error it describes is usually written in the later notation of reinforcement learning (our transcription, not the paper's own equation):

$$\\delta_t = r_t + \\gamma V(s_{t+1}) - V(s_t)$$

An encyclopedia overview summarises both lines of research and their disagreement [s03].

## What remains uncertain

Whether everyday pleasures such as a phone notification run on the same circuit is a separate claim that neither study measures [s02].

## References
"""

DECOMP = {"question": "What does dopamine signal?", "required_sections": ["Answer", "Evidence", "What remains uncertain"],
          "words": [100, 400], "profile": "brief", "level": "light"}


def build(base, tag="bench-run", level="light"):
    p = Path(base) / tag
    (p / "sources").mkdir(parents=True, exist_ok=True)
    (p / "temp").mkdir(parents=True, exist_ok=True)
    w = lambda f, t: (p / f).write_text(t, encoding="utf-8", newline="\n") if hasattr(Path, "write_text") else None
    (p / "sources" / "s01-schultz.md").write_text(SCHULTZ, encoding="utf-8")
    (p / "sources" / "s02-berridge.md").write_text(BERRIDGE, encoding="utf-8")
    (p / "sources" / "s03-wiki.md").write_text(WIKI, encoding="utf-8")
    (p / "draft.md").write_text(DRAFT, encoding="utf-8")
    (p / "query.md").write_text("What does dopamine signal?\n", encoding="utf-8")
    (p / "decomposition.json").write_text(json.dumps(DECOMP), encoding="utf-8")
    (p / "run.json").write_text(json.dumps({"tag": tag, "created": "2026-11-28T10:00:00", "profile": "brief",
                                            "level": level, "state": "running", "steps": {}}), encoding="utf-8")
    return p


def edit(path, old, new):
    t = Path(path).read_text(encoding="utf-8")
    assert old in t, f"fixture anchor not found: {old[:60]}"
    Path(path).write_text(t.replace(old, new, 1), encoding="utf-8")
