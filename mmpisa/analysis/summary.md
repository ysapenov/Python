# mmPISA-bench evaluation summary

Total evaluations: **107,500** across 84 languages and 25 questions.

## Accuracy by model, reasoning effort and translation type

| model            | effort   |   human translation acc % |   machine translation acc % |
|:-----------------|:---------|--------------------------:|----------------------------:|
| Claude Haiku 4.5 | default  |                      86.7 |                        87.2 |
| Claude Opus 4.5  | low      |                      94   |                        95.3 |
| Claude Opus 4.5  | medium   |                      95.6 |                        96.5 |
| Claude Opus 4.5  | high     |                      96   |                        97.4 |
| GPT-5.1          | none     |                      81.4 |                        82.6 |
| GPT-5.1          | low      |                      93.1 |                        94.4 |
| GPT-5.1          | medium   |                      94.2 |                        94.8 |
| GPT-5.1          | high     |                      95   |                        96.1 |

## Full grid

| model            | effort   | translation   |   evaluations |   accuracy |   avg_output_tokens |
|:-----------------|:---------|:--------------|--------------:|-----------:|--------------------:|
| Claude Haiku 4.5 | default  | human         |         10750 |       86.7 |                 515 |
| Claude Haiku 4.5 | default  | machine       |         10750 |       87.2 |                 512 |
| Claude Opus 4.5  | low      | human         |          5375 |       94   |                  96 |
| Claude Opus 4.5  | low      | machine       |          5375 |       95.3 |                  95 |
| Claude Opus 4.5  | medium   | human         |          5375 |       95.6 |                 148 |
| Claude Opus 4.5  | medium   | machine       |          5375 |       96.5 |                 144 |
| Claude Opus 4.5  | high     | human         |          5375 |       96   |                 420 |
| Claude Opus 4.5  | high     | machine       |          5375 |       97.4 |                 414 |
| GPT-5.1          | none     | human         |         10750 |       81.4 |                  11 |
| GPT-5.1          | none     | machine       |         10750 |       82.6 |                  11 |
| GPT-5.1          | low      | human         |          5375 |       93.1 |                 109 |
| GPT-5.1          | low      | machine       |          5375 |       94.4 |                 104 |
| GPT-5.1          | medium   | human         |          5375 |       94.2 |                 267 |
| GPT-5.1          | medium   | machine       |          5375 |       94.8 |                 247 |
| GPT-5.1          | high     | human         |          5375 |       95   |                 700 |
| GPT-5.1          | high     | machine       |          5375 |       96.1 |                 625 |

## Accuracy by PISA difficulty level

| difficulty   |   accuracy % |
|:-------------|-------------:|
| level 1      |         99.7 |
| level 1a     |         99.8 |
| level 1b     |         99.7 |
| level 2      |         98.6 |
| level 3      |         86.7 |
| level 4      |         98.7 |
| level 5      |         93.3 |
| level 6      |         65.3 |
