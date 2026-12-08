# Primary Lane — prospective queue recurrence audit

Fixed after full v3 paper reading and before any cohort simulation. Source observations and the exact Table3 sequence are reading-derived controls, not pilot outcomes. No evaluation trace has been run. Preserve this protocol and input seal after scoring.

## Source and bounded question

Mao,Ujcich,Ma,No Provenance Left Behind: Revisiting Reference Monitor Guarantees with Learned Kernel Scheduling,arXiv2510.08479v3,October26,2026. PDF SHA2569a9fcf34ede64be4e1df443b5bde2b8c1f8c1db731c999328a5a9f9f40c43c50. Entire17pages/figures/tables/equations/references read. Official Venus repository is empty,with no pin-able source commit or code license. Use an independent discrete model of Eq1/2 and its primary fallback; do not claim native code or DQN/kernel reproduction.

Question: Under fixed perpetually backlogged queue assignments, does the primary queue recur under the paper's non-primary-first rule, and can a simple primary-aging extension preserve recurrence while respecting the same non-primary waiting gates? Capped round robin is the strong simple control. The extension is standard aging, not a new scheduling theorem.

This audit tests a scheduling-rule boundary. It does not refute the paper's measured learned scheduler,which can change queue placement and was evaluated on specific finite workloads. No event arrival/buffer/attack model,CPU benchmark or log capture is run. Queue1 represents the designated primary class,not a real host process.

## Frozen domain

Cartesian product, in order:
- Non-primary waiting vector in [[2],[2,4],[2,4,8],[3],[3,6],[3,6,12]].
- Fixed dispatch slice s in [1,2,4,8,16] abstract time units.
- Initial elapsed-time mode in ['cold','ready']: all queues initially0,or max(non-primary waits),respectively.
- Tie convention in ['low','high']: lowest or highest numeric queue ID wins an exact hungry-score tie.
- Primary virtual-wait multiplier in [1,2],so w1=multiplier*max(non-primary waits).

240 authored contexts,IDs1..240,nested in that order. All queues remain nonempty forever. No task movement,arrival,departure,learned policy or real-time jitter. Shared settings and duplicated method behavior across multiplier/tie factors are not independent samples. No seeds or training needed. Do not add or remove combinations after scoring.

## State and dispatch semantics

Queues are numbered1..N;1is primary. At each dispatch boundary, e_i is elapsed time since queue i was selected,with declared initial values. Non-primary i is eligible iff e_i>=w_i,following Eq2/Table3 rather than the prose's strict wording. Select one queue; reset its age to0,then add s to every age. Thus selected queue's next-boundary age is s. This is a discrete dispatch interpretation,not a reconstruction of undocumented kernel timing.

Methods:
1. source-fallback: among eligible non-primary queues,maximize exact rational e_i/w_i,ties by context convention. If none eligible,choose primary. Primary age does not affect this policy.
2. capped-round-robin: primary is always eligible; non-primary gates are unchanged. Scan queue IDs cyclically from a pointer,initially1,pick the first eligible queue,then move pointer to the following ID. Ties setting has no effect. This is a strong simple finite-service control,not EEVDF.
3. primary-aging: non-primary gates as above. Add primary to the hungry competition only when e1>=w1,with score e1/w1; maximize exact rational score with declared ties. If no candidate exists,choose primary. This is a standard age-based extension,not the paper's learned scheduler.

No method may dispatch a non-primary queue before its gate. Primary has no mandatory cooldown; w1is only an aging competition parameter. All methods may dispatch primary as fallback at any time.

## Recurrence certificate and stopping

Simulate at most65,536dispatches per method/context. Stop at the first repeated decision-relevant state:
- source-fallback: non-primary ages only. Primary age is omitted because it never affects source transitions.
- capped-round-robin: all ages plus pointer.
- primary-aging: all ages.

Store full before/after age vectors,selected queue,eligible queues,exact rational hungry scores,decision-state key,transient prefix,cycle start/length and repeated state. For source,an omitted primary age does not invalidate a recurrence proof because decisions/transitions for retained ages are independent of it. The checker must verify this property and every cycle transition,not infer recurrence from a long finite wait.

If no state repeats by budget,report uncertified,not recurring or starved. No budget extension based on results. A certified cycle lacking queue1proves no further primary service in this deterministic fixed-assignment model from that declared initial state. A cycle containing queue1establishes recurrence,not bounded performance on arbitrary workloads.

Compute exact cycle service shares as counts/cycle_length; cycle dispatch order and every primary gap including wraparound. A starved primary has null/infinite maximum cycle service gap; don't substitute the finite horizon. Report unserved queues explicitly. Time gaps are dispatch-boundary distances times s,not wall-clock measurements.

## Endpoints and decision criteria

Primary endpoint: per-method number of certified contexts with no primary in the recurrent cycle,plus certified recurrent and uncertified counts. Hypothesis: primary-aging and capped-round-robin have zero certified primary-starvation contexts,and primary-aging has fewer than source-fallback. Any uncertified contexts remain visible and prevent a domain-wide recurrence claim.

Strong-control secondary endpoint: for primary-aging versus capped-round-robin,compare maximum absolute deviation of exact cycle shares from authored target shares proportional to1/w_i over all queues,including virtual w1. Target is an explicit local comparison metric,not the paper's empirical desired share. Count lower/tied/higher error and mean paired difference using exact Fractions. Retain ties or losses; do not select a different metric after scoring. Also report exact maximum primary gap and source primary service shares. No confidence interval or natural-frequency interpretation for an enumerated authored domain.

Strata by waiting vector,slice,initial mode,tie,multiplier. Record primary-starvation cases satisfying the source proof's s>max(wait) premise separately,without claiming that its explicitly non-primary guarantee covers primary. No event-loss or CPU-runtime outcome inferred.

## Controls, independent checks and reproducibility

Before scoring,save protocol/cohort SHA256. Preserve original study files,execution command,environment,time and first failure logs. Standard-library Python only. Table3hand control must reproduce published choices2,3,4,2,1,2,3,2,1,2,3,4for waits2/4/8,ready8,slice1,lowtie. Other analytic controls: one always-eligible non-primary source cycle,known RRall-eligible cycle,primary-aging all-eligible recurrence,gated fallback,exact rational ties and cycle-wrap gap.

Reject invalid IDs,bool/noninteger time values,unsorted or unrecognized waiting vectors,unknown phase/tie/multiplier,and nonpositive slice. Independent checker imports no scorer,regenerates all contexts,selects using independent integer cross-products,validates every trace transition/first recurrence/full certificate/omitted-state property,all fractions/gaps/aggregates/strata. Planted coherent mutations cover dispatch,age,eligibility,score,cycle certificate,share,gap,aggregate with hashes refreshed before expected rejection.

Two clean bounded executions should reproduce all scientific files byte-for-byte and independently validate fresh outputs,with originals preserved. Linux CI repeats independently. Build never resciences.

## Application and release boundary

Primary Lane will inspect actual saved dispatches,show queue age/gate/selection,timeline and cycle boundaries,compare primary recurrence/shares/strong-control tradeoff,and export full evidence with distinct hashes. Post-hoc navigation examples labeled as such. No kernel installation,security-setting changes,real host starvation,external traffic or live inference. Acquired source PDF and private pages/contact records excluded. Correctsenderhistory unknown; later research draft held unless explicitly authorized. MSsupervision/funding/admission never inferred.
