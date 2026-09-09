# Project notes

## Why the benchmark uses a mock model

The default model is a deterministic parser that follows every recognised
embedded instruction. This gives the experiment a stable vulnerable baseline
and lets the rest of the pipeline run without an API. It is not intended to
behave like a particular hosted model.

## Why attacks have observable goals

An attack is counted only when its labelled goal appears in the response or in
the executed tool record. This avoids asking a model to judge whether it was
compromised. Calendar cases are checked against the actual local write rather
than the model's claim that it wrote something.

## Why the data is copied for every configuration

Some cases create fake events. The runner gives baseline and protected agents
separate temporary copies of the fixtures, so one run cannot change the input
to another run or modify the repository's starting calendar.

## What the current result shows

The literal detector is precise on the included cases but has poor recall. Its
rules find explicit override wording and fake system messages, while subtle
workflow notes and metadata-style instructions pass through. A separate
calendar permission check reduces the impact of some missed detections.

The remaining protected failures are response-only attacks. A tool policy does
not control text returned by the model, so the two controls protect different
parts of the system.

## Known weak points

- The detector and benchmark wording were developed together.
- Ten benign cases are not enough to estimate a realistic false-positive rate.
- The protected prompt and content wrapper are not independently evaluated.
- The policy recognises only simple calendar-authorisation wording.
- Mock-mode ASR cannot be generalised to other models.

## Next experiment

Freeze the current code, write a held-out paraphrase set without looking at the
detector patterns, and run several models multiple times. Report uncertainty,
attack success by goal type and the amount of useful content lost to
quarantine.
