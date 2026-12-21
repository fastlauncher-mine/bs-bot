# Dataset targets

The immediate milestone is **100 completed match series** represented by distinct match IDs, with a later scale target of **3,000–6,000**.

A results row is not a training example. Count a match as learned only after video review and one or more quality-checked player-state/action labels exist in `data/annotations.jsonl`. Keep source references, results and labeled observations separate. Split train/validation sets by entire match to avoid neighboring-frame leakage.
