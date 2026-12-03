# TikTok Interview Prep · 10 Résumé Project Deep Dive

[Related practice and self-checks](../study/05-interview-practice.md#1-practice-a-project-deep-dive-from-a-one-page-brief)

**MLE / RS · Medium.** The source notes rate the frequency as Very high. The latest report is dated October 29, 2026. The topic comes up in phone screens, onsite coding rounds, project deep dives, and final rounds. A common format is a brief introduction followed by 15–30 minutes on one project. Some rounds spend most of the time on the project. A research scientist interview may open with about 15 minutes on a paper.

Use this note as a script for practicing the oral review of your résumé projects. For general project and behavioral preparation, see the [interview prep overview](../README.md). Here, practice connecting your decisions to concrete implementation details and experiments.

## Prepare a card for each project

Choose two or three substantially different projects whose implementations and experiments you can explain. Prepare a 90-second opening for each, then use the table to check every résumé bullet. Use real data and metrics whose sources you can explain.

| What to explain | What to put on the card |
| --- | --- |
| Problem and constraints | Who had the problem, and what was it? What hard requirements applied to budget, scale, latency, or delivery time? |
| My contribution | What I decided, what I implemented myself, and what the team and other contributors owned. Point to an interface, model component, or experiment script |
| Technical choices | Include at least one credible alternative you considered at the time. Where did it perform better? Which constraint decided the choice? What would make you change it? |
| Verifiable results | Include the baseline, metric denominator, data slice, evaluation window, measurement method, and uncertainty. Describe user outcomes, system metrics, and model metrics individually |
| Failure and next step | Why was the first hypothesis wrong? What was the smallest controlled comparison that narrowed the possibilities? If you did the project again, what would you change first and how would you test it? |

**Bilingual opening.** For the Mandarin version, practice this structure. “This project served [users], and the hardest constraint was [constraint]. I owned [scope] and made [key decision]. I verified it using [evidence], and [limitation] remained.” Use the same facts in English. “I owned [scope]. Under [constraint], I chose [approach] over [alternative] because [evidence]. We measured [result] on [population or workload], with [limitation] remaining.”

## Reconstruct one end-to-end path at the whiteboard

- **Model project.** Trace a single example through cleaning, labeling, features, model, loss, evaluation, and deployment. Explain why the loss fits the labels and the objective, how you selected the baseline, how you split the data, and which slice's failures changed your decision. If the résumé mentions dropout, explain why training randomly zeros and rescales activations, what happens at inference, and how you validated using it. [PyTorch Dropout](https://docs.pytorch.org/docs/stable/generated/torch.nn.Dropout.html)
- **Retrieval and backend project.** Use one query to explain the schema, index, filters, cache keys and invalidation, and fallback. If you used Elasticsearch, explain how an analyzer processes `text` for full-text search, how `keyword` supports whole-value matches, and why you chose those mappings. [Elasticsearch text](https://www.elastic.co/docs/reference/elasticsearch/mapping-reference/text) · [Elasticsearch keyword](https://www.elastic.co/docs/reference/elasticsearch/mapping-reference/keyword)
- **Research project.** Tell the story of the paper through the problem, hypothesis, decisive experiment, and limitations. List the three assumptions most likely to be challenged. For each, identify a comparison that could falsify it. If there's time for a presentation, bring one main results figure and one figure from a key ablation, and be ready to explain the axes, baselines, and your contribution.

**Explaining a tradeoff in 30 seconds.** “The constraint was A. I compared X and Y. X gave us benefit B at cost C. I used D to verify it, and I would revisit the choice if E changed.” For scale questions, use figures you understand to discuss peak QPS, latency percentiles, or unit cost. Clearly identify which figures came from load tests and which were estimates. If asked how to add an LLM, identify the user task and a measurable improvement, then pick one bounded step to compare against the current baseline.

**Follow-up on comparisons.** If a résumé bullet claims an “N% improvement,” write down the old value, the new value, and the unit of analysis. Explain whether you measured the change on the same test set, in a single randomized online experiment, or before and after launch. If you changed retrieval and the model at the same time, prepare a controlled comparison that swaps each old component back in individually, or explain what conclusions the available data support.

**Timed drill.** Spend one minute on the introduction, three minutes diagramming the path, 14 minutes alternating between model and architecture questions, seven minutes on metrics and one failure, and the last five minutes on extensions and what you would redo. Mark résumé claims that make you hesitate, gather the evidence you need, and practice again.

Previous problem [09 · Dynamic K from Retrieval to Ranking](09-dynamic-k-retrieval.md).
