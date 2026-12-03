# Google Interview Prep · 20 DeepMind Research Scientist Paper Presentation and Defense

[Related practice and self-checks](../study/05-interview-practice.md#2-build-a-research-defense-around-the-evidence)

**Research presentation and defense · RS.** A candidate report dated 2026-08-13 describes a round where you present a paper you contributed to and answer follow-up questions about the research. Use your invitation to confirm the presentation length and format. Bring your actual results figures, ablation experiments, and records of who did what, and rehearse with the framework below.

## Summarize the paper in five sentences

1. **Question.** Which phenomenon is worth explaining? Under what specific conditions does existing work fail to explain it?
2. **Hypothesis.** What do you think causes the phenomenon? What should you observe if your hypothesis holds?
3. **Decision.** Which key decision did you make yourself? Why can that design test the hypothesis?
4. **Evidence.** Which baseline, control, or ablation best supports your claim? Which alternative explanation does it rule out?
5. **Limits.** Under what conditions might the method still fail? What result from your next experiment would make you revise your claim?

Rehearse the opening twice. Give yourself 90 seconds to cover the main argument on the first pass. On the second, add your most important results figure. Start with the finding, then explain the axes and comparison conditions. Make clear which conclusions the paper established and which explanations you are proposing now.

**Prepare three lines of notes for the results figure.** On the first line, record the unit of comparison, sample size, and baseline. On the second, write down whether the data and inference budgets are matched. On the third, name a result that would narrow your conclusion. If samples from the same source are highly correlated, note how you calculated the current error bars and be ready to explain how you would re-estimate uncertainty by resampling at the source level.

## Alternative designs

Fill in this table for your own paper. In the last column of each row, write down an observation that would change your decision.

| What could change | Alternative | Why you chose the original approach | Evidence that would change your decision |
| --- | --- | --- | --- |
| Data or task setup | Use data from an independent source or switch to a task that better reflects deployment | Which labels and control variables mattered most for testing the hypothesis? | The effect disappears or reverses across data sources |
| Model or training objective | Use a simpler model or keep the model fixed and change only the objective | Did the difference come from model capability, compute, or the training signal? | A simpler baseline achieves the same improvement with matched data and compute budgets |
| Evaluation metrics | Measure average performance, performance on key slices, and the results of human review | Which failures does the primary metric capture, and which does it miss? | The overall metric improves, but the errors that matter most occur just as often |

## VLM follow-up · Does the gain come from visual capability, post-training, or evaluation bias?

Start by describing the base model, training data, the components you froze or updated, the post-training objective, and the controls you actually ran. For the defense, you can propose a three-way comparison using the same base model. Compare the original model, a version trained on an equal amount of additional general data, and a version that uses the post-training data under study. Match the training budget and inference conditions and identify what changes across the three groups. If the claim depends on visual evidence, add controls that remove or swap the image, or change the crucial visual evidence while keeping the text fixed. Test again on independent data sources or under different visual conditions.

**Hypothetical scenario.** Your paper claims that post-training improves the model’s ability to locate evidence in images. Give every model the same accurate OCR text, then have them answer paired examples in which the text stays fixed and the target moves. To measure whether the answers track the image, divide the number of pairs answered correctly on both images by the total number of valid pairs. If the model keeps giving its old answer when the target moves, narrow your claim about improved localization. If the main research contribution is the evaluation, show which previously missed failures the new metric detects and whether those failures also appear on independent data and with other base models.

## Run a challenging mock defense

Ask your partner to pose only follow-up questions. Why is the problem worth solving? Which assumption is most fragile? If a key control fails, which sentence would you remove from the paper? If you had only a week of compute, which alternative explanation would you test first? If you get stuck, describe what the existing evidence establishes and propose a feasible experiment. Specify the control, the main metric, and the results that would support or refute your hypothesis.

See the previous question, [19 · Google Hiring Assessment](19-google-hiring-assessment.md).
