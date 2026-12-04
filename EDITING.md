# Editing the report

## LaTeX basics for `report/main.tex`

| You want | Type this |
| --- | --- |
| A percent sign | `\%` |
| A dollar sign | `\$` |
| An ampersand | `\&` |
| Italic | `\textit{words}` |
| Bold | `\textbf{words}` (only in table captions; no random bold in the text) |
| A new paragraph | a blank line |
| A "Table 3" reference that doesn't break across lines | `Table~3` |

An unescaped `%`, `$` or `&` is the most common reason Overleaf shows an error.

## Where things are in `main.tex`

Search the file for these headings:

- `Portfolio Implementation` (Section 2, pages 2 to 4)
- `Integrated Recommendation` (Section 3, pages 5 to 12)
- `Team Reflection` (end of Section 3)
- `References` (its own page; keep it in alphabetical order, APA format)

Tables sit between `\begin{table}` and `\end{table}`. Each row ends with `\\` and columns are separated by `&`.

## Page limits (the report is at the maximum now)

| Section | Limit | Now |
| --- | --- | --- |
| Title page | 1 page | 1 |
| Portfolio Implementation | 2 to 3 pages | 3 |
| Integrated Recommendation and Reflection | 6 to 8 pages | 8 |
| Total, excluding References | 9 to 12 pages | 12 |

Page 12 is full. If you add words anywhere in Section 3, cut the same amount somewhere else. Section 2 must end before page 5, because Section 3 starts on a new page.

## Rules that are easy to break

- Keep the strategy the same as the IPS in `docs/deliverables/IPS_submitted.txt`. The Final Report can't change it.
- Don't add WInS gains or losses to the long-term projections. They stay in Section 2 only.
- Only permitted investments: stocks, ETFs and Treasury bonds on WInS. No individual TIPS or STRIPS.
- Don't repeat the IPS or the Trading Notes Analysis text.
- Times New Roman 12, double spaced, 1-inch margins, page numbers bottom left. The LaTeX setup already does this.
- Every source cited in APA, including any AI use, with 1 to 2 sentences on how it was used.

## Still to do before submitting

- [ ] Add the AI-use citation to References (APA, with 1 to 2 sentences on how it was used).
- [ ] Upload the signed school letter under "School Documentation".
- [ ] Optional: add one true sentence to the Team Reflection about how the six of us split the work.
