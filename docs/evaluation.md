# Evaluation notes

How well do the extraction methods work? Measured on a hand-labelled sample, not guessed.

## Setup

- Sample: 30 tech postings from the Arbeitnow API (one source, Germany and Europe).
- Gold labels: 244 skills (`data/labels.csv`) plus role family, seniority and German requirement (`data/labels_meta.csv`). One annotator: drafted with an AI assistant, spot-checked by the author.
- Skills metric: micro-averaged precision, recall and F1 over all postings. Spelling variants map to one name through `dbt/seeds/marts/skill_aliases.csv`.
- Decision rules were fixed before the experiments they judge. The 0.90 skill-precision floor was set after the first comparison and before the prompt experiment. The 15-point rule for LLM labels was set before the label results.

## Skills

| method | precision | recall | F1 | failed | s/posting |
| --- | --- | --- | --- | --- | --- |
| rules (57-skill vocabulary) | 0.943 | 0.410 | 0.571 | 0 | - |
| qwen2.5:7b, prompt v1 | 0.542 | 0.721 | 0.619 | 0 | 3.7 |
| qwen2.5:7b, prompt v2 | 0.464 | 0.762 | 0.577 | 0 | 4.2 |
| qwen2.5:3b, prompt v1 | 0.417 | 0.549 | 0.474 | 3 | 1.7 |

- Rules use a closed vocabulary: they almost never invent a skill, but cannot find one that is not on the list.
- The 7B model finds more, but reports many broad terms (ai, documentation, security) that the labels do not count as skills.
- Prompt v2 (stricter definition) raised recall by 0.04 and lowered precision by 0.08. A 7B model follows the examples in the prompt, not the rule behind them. Reverted.
- The 7B model varies by about 0.02 precision between runs, even at temperature 0.
- The 3B model had three timeouts and mangled tool names. Not usable.

## Role, seniority and German requirement (qwen2.5:7b, prompt v1)

| field | scored | accuracy | majority baseline | verdict |
| --- | --- | --- | --- | --- |
| role_family | 23 | 0.78 | 0.48 | passes (+30 points) |
| seniority | 18 | 0.83 | 0.78 | fails (+5 points) |
| german_required | 29 | 0.72 | 0.72 | fails (0 points) |

- Postings whose label could not be judged from the text were left blank and are not scored.
- german_required: `fluent` was right 8 of 8. The model answered `none` seven times for postings that never mention German, mostly postings from the UK, the Netherlands and France. It infers from context, while the labels count explicit statements only.
- seniority: two `junior` postings were labelled `intern_or_working_student`; one of them mentions Werkstudent only as past experience.
- role_family: the weakest class is it_ops_security (0 of 2).

## Decisions

- Skills shown in the dashboard come from rules plus a curated vocabulary.
- role_family comes from the LLM.
- seniority: planned rule on title keywords (Praktikum, Werkstudent, intern, junior, senior).
- german_required: `fluent` is accepted as the model says it. `none` and `basic` are accepted only when the text contains an explicit phrase, otherwise `unknown`.

## Limits

- 30 postings, one source, one annotator, one run per setting. Numbers are indicative.
- The sample has no internship posting and no posting that says German is not needed.
- Prompt and vocabulary tuning used the same 30 postings, so a final number needs fresh postings.

## Vocabulary extension

Fifteen skills that the rules missed in at least two labelled postings were added, and the `rest api` pattern now also accepts a capitalised `REST`. A name qualified only if it is a real tool, language or framework and cannot be an everyday word. Names missed in a single posting were left out on purpose. The tech-role flag also accepts French and Dutch developer titles.

| Rules | Precision | Recall | F1 |
| --- | --- | --- | --- |
| Before | 0.943 | 0.410 | 0.571 |
| After | 0.957 | 0.545 | 0.695 |

The names were chosen from the same 30 postings they are scored on, so the recall gain is optimistic and needs fresh labels to confirm.

Known limits: a bare `Helm` is not matched because it is also the German word for helmet. `RAG`, `EKS` and `REST` count only when written in capitals. `Go` is not matched.
