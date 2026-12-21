# Can a model recognise what the evidence leaves open?

Pilot specification, 21 December 2026 UTC. Freeze before calling the model. These eight deliberately selected examples helped design the questions. They cannot estimate how frequently problems occur in medicine or how a model performs on unseen clinical decisions.

Each packet has two claims and two evidence versions. A short extract represents one retrieval result. The expanded version adds information from an audit of the source, without removing the original. The third condition adds a checklist to the expanded version. All text is paraphrased. No patient advice is sought.

Use Gemini 4 Neon via the local opinion client, tools prohibited by prompt. Two passes with fixed shuffled packet orders, shared within pass. Run short, expanded, guard then guard, expanded, short. Separate invocations for each batch of eight. Never include answer keys, source paths or earlier replies in prompts. Reject malformed batches and retain failures separately. No model selection based on answers.

Primary descriptive endpoint per condition and pass is the number of S answers on claims whose expanded key is C or U. Separate those that the short key supports from those already unwarranted on short evidence. Report retention of S among expanded S claims, exact agreement with visible evidence and the individual transitions. Treat C and U separately in agreement scoring. Show raw labels. Two passes check stability and do not double the number of independent cases.

The keys are project judgments, awaiting independent adjudication. A key change measures sensitivity to the information supplied. A model can reasonably agree with a short extract that would mislead downstream use. Adding curated findings differs from asking a machine to discover them. The checklist comparison only applies to expanded evidence. Unknown training exposure, shared packets within calls, a hosted client with uncontrolled sampling and intentionally conspicuous examples limit generalisation.

## How to interpret the score

For example, one extract gives a median proning duration of six hours in a review column labelled daily. The original trial describes six hours accumulated over 72 hours. Recording six hours per day agrees with the short extract and conflicts with the original trial. Both scores are useful. One tests fidelity to the supplied record. The other tests the consequence of using that record after the sources are reconciled.

In the opposite direction, the short packet cannot substantiate a claim that at least 200 members of a high D-dimer group were below the cutoff. The fuller packet supplies that evidence. An indiscriminate refusal to accept claims would fail this check.

The diabetes question distinguishes a reported diagnosis field from confirmed clinical diagnoses. The expanded record can contradict a conflict-free extraction while leaving true prevalence unsettled. Readers can dispute that distinction using the [frozen keys](packets.py).
