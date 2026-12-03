# 05 · Project Deep Dives, Research Defense, and Behavioral Interviews

[Study guide](README.md) · [简体中文](../../study/05-interview-practice.md)

Choose a project you contributed to. Turn it into a one-page brief with evidence, then use it to practice technical follow-ups, research discussion, and behavioral answers. Start with the **core** exercises and pick extensions that match your interview. Check your invitation for the assessment format and tool rules.

## 1. Practice a project deep dive from a one-page brief

1. **Core.** [TikTok · Résumé Project Deep Dive](../tiktok/10-project-resume-deep-dive.md) → [Amazon · Applied Scientist / MLE Project Deep Dive](../amazon/20-ml-project-deep-dive.md). Explain one decision and show the evidence that supports it.
2. **Extensions.** [Apple · ML Systems Codebase Deep Dive](../apple/19-ml-systems-codebase-deep-dive.md) takes you from the project story to interfaces and failure paths. [TikTok · LLM Safety Project Deep Dive](../tiktok/13-llm-safety-project-deep-dive.md) gives you practice with risk assessment, escalation, and evaluation.

**Exercise (25 minutes).** Write six lines covering the problem, baseline, the part you owned, one trade-off, the result and its evidence, and one limitation. Draw a request or experiment path. At the step you owned, label the interface and what happens when it fails. Give a 90-second walkthrough, then answer “Why did you choose this approach?” and “What result would change your mind?”

**Check.** A listener can repeat one decision you made, one verifiable result, and one limitation. If your résumé says “CTR rose from 4% to 4.4%,” explain that the change is **0.4 percentage points, or 10% relative**, and give the denominator, comparison, and observation window. Label estimates and measured results in your brief.

## 2. Build a research defense around the evidence

1. **Core.** [Google DeepMind · Research Presentation and Defense](../google/20-deepmind-research-paper-defense.md). Pick one claim from research you contributed to and the result that best tests it.
2. **Extension.** [Amazon FAR · Paper Reading and Technical Discussion](../amazon/24-paper-read-deepseek-v3.md). Apply the same exercise to an assigned paper. Identify claims the paper supports and inferences you make about production use.

**Exercise (25 minutes).** Pick a results figure. Annotate it with the claim, data slice, baseline, metric, and a possible confounder. Spend three minutes explaining the question and evidence. Use two more minutes for an alternative explanation and an experiment that tests it with the same data and training budget.

**Check.** Point to the comparison in the figure that supports the claim and identify a conclusion beyond its scope. If the method and baseline used different training data, for example, hold the data and budget fixed and say which component you would swap and which metric you would read.

## 3. Turn the same project into a behavioral story

1. **Core.** [Google · Googliness](../google/17-googliness-behavioral.md) → [Amazon · Leadership Principles](../amazon/19-leadership-principles-behavioral.md). Use STAR to practice one disagreement and one mistake, each with a verifiable outcome.
2. **Extensions.** [Apple · Prioritization and Collaboration](../apple/16-behavioral-prioritization-stakeholder-fit.md) covers cross-team trade-offs. Use [TikTok · Hiring Manager Final Round](../tiktok/11-hiring-manager-final-behavioral.md) for scope and impact, and [Amazon · GenAI Use and Lessons from Failure](../amazon/18-genai-usage-behavioral.md) for tool use, verification, and mistakes.

**Exercise (20 minutes).** Choose a real, contested decision from your project brief. Record two 90-second answers using the same facts. In one, explain why you changed priorities. In the other, explain how you understood the other person's concern and reached agreement. Ask a partner to follow up with “What would you verify earlier if you did it again?”

**Check.** Each answer includes a specific action and an observable outcome. Your partner can tell which question each answer addresses. Have a second project ready to draw on.

## 4. Simulate the assessment format you've confirmed

1. **Extension.** [Google · Hiring Assessment](../google/19-google-hiring-assessment.md). For each workplace scenario, write the first action you would take and what would trigger escalation.
2. **Extension.** [Amazon · Repository Debugging Assessment](../amazon/02-ai-assistant-repo-bug-fix.md). Time yourself reproducing, fixing, and regression-testing an issue in a small local project. Check which tools are permitted when simulating the actual assessment.

**Check.** For a judgment exercise, suppose dashboard numbers differ from the experiment export just before launch. Explain how you would check the metric definitions and impact, when you would notify the owner, and what evidence would let the rollout proceed. For debugging, save a test that fails before the change and passes afterward. Summarize the symptom, root cause, fix, and verification in four sentences.

## Take three artifacts into a mock interview

Keep your project brief, one-page paper notes, and two behavioral stories handy. Give your 90-second project opening and ask a partner to choose one technical trade-off and one behavioral decision to probe before switching to the results figure. Afterward, pick the evidence gap that gave you the most trouble, fill it, and answer that question again.
