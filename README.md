# Primary Lane

Inspect who receives service under a saved queue rule. This independent discrete-model audit follows the Eq 1/2 queue-selection backbone in Mao, Ujcich and Ma's Venus paper, compares capped round robin and a standard primary-aging extension, and exports complete recurrence evidence.

In 240 prospectively frozen backlogged-queue contexts, the source fallback model has no primary dispatch in 168 recurrent cycles. Aging and capped round robin both serve primary in all 240. Aging has lower authored target-share error in 166 and ties in 74. These results concern declared fixed queue assignments and timing, not the learned Venus implementation, kernel performance or event completeness.

Serve website over HTTP, for example `python -m http.server 8000 --directory website`. The dispatch desk selects a saved context, method and queue; replays transitions; marks the cycle boundary; inspects age, gate and exact state; and exports JSON. The atlas filters and exports CSV. Plotted positions are approximate, while saved transitions, shares and cycle certificates use exact integers/fractions.

Python standard library only. Run `python research/check.py`, `python research/controls.py`, `python research/fresh_check.py`, then `python build.py`. The independent checker imports no scorer. It uses integer cross-products to check all dispatches, exact state projection, cycle replays, eligibility, gaps, shares and strata. Fresh checking runs two isolated studies and preserves originals. Build does not recompute science. The historical freeze script refuses to replace an existing seal; use included frozen inputs.

Read PROTOCOL.md, FINDINGS.md, SOURCES.md, DEVIATIONS.md and QA.md. No author implementation was available in the empty linked repository. No learned model, eBPF, sched_ext, kernel change, Sysdig/eAudit or attack workload executes here. Private source acquisitions and contact correspondence are excluded from publication. Root MIT covers independently authored code.
