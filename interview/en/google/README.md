# Google and Google DeepMind Interview Prep

[Study guide](../study/README.md) · [简体中文](../../google/README.md)

[Interview preparation across companies](../README.md)

## Overview

These notes are for machine learning engineers (MLEs) and research scientists (RSs). Google MLE candidates can practice algorithm coding, ML oral questions, and system design. Research candidates should be able to connect the question, method, and evidence, and explain why alternative approaches might work.

- **Google.** After you apply, the recruiting team assesses your fit and contacts candidates. These candidate reports cover a hiring assessment, technical screens, onsite coding or system design, ML specialization discussions, and behavioral interviews. Prepare for any of these formats and use the invitation for your position to confirm the order and number of rounds. Google’s virtual interview guide also explains that tools vary by interview format. [Google Careers · Application process](https://support.google.com/googlecareers/answer/6095391) · [Google · Virtual interview guide](https://services.google.com/fh/files/misc/general_virtual_interviews_candidate_resource.pdf)
- **Google DeepMind.** The official guide describes a typical process of an introductory conversation, skills interviews, final interviews, and a hiring decision. Skills interviews and preparation requirements vary by role. The RS paper presentation and defense in these notes comes from one candidate report. Use it to practice explaining your contribution, evidence, and limitations. [Google DeepMind · Interview process](https://deepmind.google/careers/) · [Google DeepMind · Interview guide](https://storage.googleapis.com/deepmind-media/DeepMind.com/Assets/Docs/interviewing-at-google-deepmind.pdf)

## Prepare behavioral, project, and research examples first

Choose an ML project you worked on directly. Prepare 90-second and five-minute versions that each cover a decision you made, the comparison baseline, how you measured the results, and a failure case. For an RS paper discussion, choose research you can defend and bring a central result, a limitation, and a follow-up experiment that can distinguish two explanations. For behavioral interviews, prepare examples of a disagreement, difficult feedback, and a decision you made with incomplete information. Use STAR to explain what you did and how you verified the outcome. [Google DeepMind · Interview guide](https://storage.googleapis.com/deepmind-media/DeepMind.com/Assets/Docs/interviewing-at-google-deepmind.pdf)

| Format | Practice goal |
| --- | --- |
| [17 · Behavioral Interview (Googliness)](17-googliness-behavioral.md) | Prepare STAR stories from real experiences and bring evidence for follow-up questions |
| [18 · ML Fundamentals and Research Deep Dive](18-ml-domain-deep-dive.md) | Practice whiteboard derivations and specialization questions, and connect concepts to your own project |
| [20 · DeepMind Research Scientist Paper Presentation and Defense](20-deepmind-research-paper-defense.md) | Practice explaining the research motivation, alternative designs, and limitations, and defending your claims |
| [19 · Google Hiring Assessment](19-google-hiring-assessment.md) | Review reported noncoding assessment formats and practice with original workplace judgment scenarios |

## Technical exercises

Solve the static version first, then change one constraint in a follow-up. For islands, add land incrementally. For top-k, impose a memory limit. For signal propagation, allow at most one obstacle removal. For design exercises, define the primary metric and guardrails, then cover the data, model, serving, and online evaluation. Each note specifies its input assumptions and examples for practice and explains the variants mentioned in candidate reports.

### Algorithms and data structures

| Exercise | Focus |
| --- | --- |
| [01 · Interval Scheduling and Resource Allocation](01-interval-scheduling.md) | Define how coincident endpoints behave, then distinguish minimizing resources from scheduling intervals |
| [03 · Number of Islands](03-number-of-islands.md) | Search using four-way adjacency, then handle incremental additions of land |
| [05 · Top-K Frequent Keys in Large Logs](05-top-k-frequent.md) | Methods for selecting candidates, external sorting, and sharding by key |
| [10 · Cut a Necklace to Split D and R Evenly](10-necklace-equal-halves.md) | Circular windows and the conditions for an equal split |
| [11 · Sum the Elements of Constant-Step Subarrays](11-sum-good-subarrays.md) | Accumulate contributions by right endpoint and handle changes in direction |
| [12 · Find All Bad Pairs with runTest](12-find-all-bad-pairs.md) | Partition items into groups with no internal bad pairs, then compare cross-group pairs and the number of oracle calls |
| [13 · Constant-Time Range Duplicate Queries](13-range-duplicate-check.md) | Previous occurrence positions and preprocessing for range queries |
| [14 · Multi-Source BFS and Signal Propagation](14-multi-source-bfs.md) | Nearest sources, unreachable points, and a single shared choice of which obstacle to remove |
| [15 · Decode String](15-decode-string.md) | A stack for nested expressions, repeat counts, and output length |

### ML system design

- Use Watch-next recommendations to practice candidate retrieval, ranking objectives, and online evaluation. [16 · ML System Design](16-ml-system-design.md)
