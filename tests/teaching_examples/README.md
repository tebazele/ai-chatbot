# Teaching examples — deliberately bad graders

These rubrics are **not** wired into `promptfooconfig.yaml`. They exist as
discussion artifacts for the conference talk on QA for non-deterministic
systems.

| File | What's wrong with it |
| --- | --- |
| `bad_grader_vague.txt`   | "Is this a good answer?" — no criteria, no ground truth, no rationale. The judge substitutes its own taste, which drifts. |
| `bad_grader_leading.txt` | Frames the answer as "impressive" and asks the judge to "agree" — primes the judge toward PASS regardless of what the assistant said. |

## Live-demo move

Temporarily swap one of these into a real test (e.g., test 5 in
`promptfooconfig.yaml`):

```yaml
# Original
- type: llm-rubric
  value: file://graders/business_overview_grounded.txt

# Swap for the demo
- type: llm-rubric
  value: file://teaching_examples/bad_grader_leading.txt
```

Run with `--repeat 5` and watch:

- The **vague** rubric produces wildly different pass/fail verdicts on the
  same answer across runs.
- The **leading** rubric returns near-100% pass even on answers that
  obviously fabricate data.

Then revert. The contrast with `graders/*.txt` (explicit pass criteria,
explicit fail criteria, ground-truth references) is the punchline.
