<p align="center">
  <a href="#pick-a-sentence"><img width="100%" src=".github/readme/cover.svg" alt="Text Summarizer · Compare summaries"></a>
</p>

<p align="center">
  <a href="#pick-a-sentence">Pick a sentence</a> &nbsp; · &nbsp; <a href="#run-locally">Run locally</a> &nbsp; · &nbsp; <a href="#dataset">Dataset</a> &nbsp; · &nbsp; <a href="#screenshots">Screenshots</a>
</p>

**Text Summarizer** selects sentences from an article and keeps them in their original order. Switch ranking methods to see how often an important sentence loses to an unusual one.

## Pick a sentence

Read the passage once. If you could keep **one sentence**, which would it be?

> The library opens at eight. Students asked for longer library hours during exams. The library added evening hours for students. The cafe closes at six.

These are the outputs of [the ranking functions](ranking.py) for this passage. Expand a method to compare its choice with yours.

<details>
<summary><strong>Frequency</strong> · Which sentence contains the most recurring terms?</summary>

> Students asked for longer library hours during exams.

The second sentence gains weight from repeated words including *students*, *library* and *hours*. It also earns points for other content words.

</details>

<details>
<summary><strong>TF-IDF</strong> · Which detail stands out?</summary>

> The cafe closes at six.

The cafe sentence gets the highest score here. Its distinctive words help it outrank the update about the library. A rare detail can distract from the main story.

</details>

<details>
<summary><strong>TextRank</strong> · Which sentence ties the story together?</summary>

> The library added evening hours for students.

TextRank links sentences by the number of words they share, adjusted for length. This sentence connects the request for longer hours to the library’s response.

</details>

<details>
<summary><strong>LexRank</strong> · Does weighting rarer words change the choice?</summary>

> Students asked for longer library hours during exams.

Yes. LexRank builds TF-IDF vectors and keeps cosine similarity links of 0.15 or more. Both graph methods use the same centrality calculation, with different edge weights. Try changing “Students” to “Visitors” and compare the results.

</details>

## Run locally

```sh
git clone https://github.com/Kalyan-23/Text-Summarizer-Using-NLP.git
cd Text-Summarizer-Using-NLP
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Paste the passage into the text area, choose a method and select **Process**. The default selects about 30% of distinct sentences, up to five. Adjust the sidebar percentage and cap, then download the result as text. Try the comparison view to see the methods side by side.

The analysis tools also show [keywords](app.py), reading time, word-list sentiment and rule-based entity guesses. Adjust the reading speed from 100 to 400 words per minute.

Run `python -m unittest` to verify both ranking methods, duplicate handling and sentence limits.

## Dataset

Pasted text works on its own. To explore news examples, download the [News Summary dataset](https://www.kaggle.com/datasets/sunnysai12345/news-summary) and upload the extracted CSV. The file is separate from this repository.

| Format | Article | Reference summary |
| --- | --- | --- |
| News Summary | `ctext` | `text` |
| CNN / Daily Mail | `article` | `highlights` |

## Screenshots

<details>
<summary><strong>Open the original three interface screenshots</strong></summary>

![Text Summarizer — application screenshot 1](https://github.com/user-attachments/assets/76e29b31-56cc-4e8e-a566-2af97100fc54)

![Text Summarizer — application screenshot 2](https://github.com/user-attachments/assets/c72d59c8-c00d-487c-9e7a-43d3487c1543)

![Text Summarizer — application screenshot 3](https://github.com/user-attachments/assets/9eaf6170-6dda-46a1-821e-451d7d728335)

</details>

[Application](app.py) · [Dependencies](requirements.txt)

## Diversity and reference-based evaluation

The selector now balances normalized ranking scores against Jaccard overlap
with already selected sentences, reducing near-duplicate summary points.
Pass `diversity=0` to `summarize` for pure ranking or adjust it from 0 to 1.

To compare the four algorithms against human-written reference summaries,
create `references.jsonl` with one JSON object per line containing non-empty
`text` and `reference` strings, then run:

```bash
python evaluate.py references.jsonl --ratio 0.3 --max-sentences 5
python -m unittest -v
```

The report shows mean ROUGE-1 and ROUGE-L F1, measuring word overlap and
sequence overlap. These are reference-based diagnostics, not proof of factuality.
