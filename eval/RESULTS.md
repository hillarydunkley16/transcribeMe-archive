# Model comparison

Pages per model: 5. One run per page per model, same prompt and image for every model, default temperature.

Winner: claude-sonnet-5-5 (lowest mean word error rate, ties broken by character error rate)

## Averages

| Model | Pages scored | Mean CER | Mean WER | Mean seconds | [illegible] | [word?] | Input tokens | Output tokens |
|---|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 | 5 of 5 pages | 37.7% | 41.0% | 5.2 | 0 | 2 | 25395 | 3498 |
| claude-sonnet-5-5 | 5 of 5 pages | 9.2% | 7.7% | 3.3 | 0 | 0 | 25395 | 1536 |

## Per page

| Page | Model | CER | WER | Seconds | Result |
|---|---|---|---|---|---|
| page_1 | claude-haiku-5-5 | 6.7% | 8.5% | 3.1 | ok |
| page_1 | claude-sonnet-5-5 | 5.3% | 5.9% | 3.0 | ok |
| page_2 | claude-haiku-5-5 | 76.8% | 76.1% | 5.8 | ok |
| page_2 | claude-sonnet-5-5 | 7.9% | 4.5% | 2.2 | ok |
| page_3 | claude-haiku-5-5 | 7.0% | 15.4% | 3.6 | ok |
| page_3 | claude-sonnet-5-5 | 3.9% | 4.0% | 4.2 | ok |
| page_4 | claude-haiku-5-5 | 5.0% | 10.0% | 4.7 | ok |
| page_4 | claude-sonnet-5-5 | 4.8% | 7.3% | 3.4 | ok |
| page_5 | claude-haiku-5-5 | 93.2% | 95.2% | 8.7 | ok |
| page_5 | claude-sonnet-5-5 | 23.9% | 16.9% | 3.8 | ok |

CER and WER are edit distance divided by the length of the manual transcription (characters, words). Lower is better. Failed pages are left out of the averages.
