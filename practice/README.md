# Practice room

[Open in English](https://chalai.github.io/ML-Interview-Atlas/) · [打开中文版](https://chalai.github.io/ML-Interview-Atlas/#zh/practice) · [Python lab](coding/README.md) · [Python 编程练习](coding/README.zh-CN.md)

## Run a short mock interview

1. **Start with the question.** State a simplifying assumption and work a small example aloud. Use the countdown if you like. Running out of time does not submit anything. Download your reasoning before refreshing if you want to keep it.
2. **Check your reasoning.** Compare your answer with the worked example. Of the three criteria, mark only those you covered unprompted. A different solution can satisfy the same criteria. These are self-ratings. No model sees or grades your work.
3. **Answer the follow-up.** Which part of your solution fails under the new constraint? Open the paired study note for a more detailed explanation.
4. **Come back later.** The queue prioritizes overdue reviews, then new exercises and finally scheduled ones. It favors a variety of topics within a priority group. Filter the question bank by topic, company or review status to practice a narrower set.

A score below three schedules another attempt tomorrow. Full scores advance through 3, 7, 14 and 30 days. Repeating a full score on the same date cannot increase the interval. This is a study schedule, without an estimate of your actual interview readiness.

## Data and reproducibility

The optional timer and drafts live in the open tab. Only your latest score, review level and calendar dates for each exercise are saved in browser storage. Browser storage may be unavailable, especially for local files. The progress page can export a JSON backup. Check its contents before sharing. Restoring replaces the current ratings after confirmation. Open the [downloadable app](https://github.com/CHALAI/ML-Interview-Atlas/releases/download/v1.0.0/atlas.html) offline for practice. Following links to the repository requires a connection.

Each question in [cards](cards/) has a stable ID matching the numbered pair of English and Chinese notes. The questions use new scenarios. Company labels connect them to the study guides and make no claim about what an employer asks.

The [ranking lab](https://chalai.github.io/ML-Interview-Atlas/#lab) uses the [retrieval notebook](../interview/labs/retrieval-budget.ipynb) protocol. For each budget from 2 to 16 candidates, [the generator](../scripts/lab.py) chooses the highest-coverage feasible margin on 300 calibration requests, breaking ties by average cost and then smaller margin. It evaluates those frozen choices on 500 different synthetic requests. No tested margin qualifies at a budget of 2. The coverage metric counts retained items from the full ranker's top two. It cannot measure user satisfaction. Selecting a preferred budget after exploring the holdout requires fresh data to evaluate that choice.

## Build locally

Use Python 3.10+ from the repository root and a fresh output directory. Node.js 20+ runs the scheduling tests. The app ships without third-party scripts or remote fonts.

```sh
python3 scripts/build.py dist/site
python3 -m unittest discover -s tests
node --test tests/model.test.cjs
python3 practice/coding/check.py --reference
```

Open `dist/site/index.html` in a browser. The build validates bilingual coverage before combining the prompts, styles, scripts and computed lab into one file. HTML is generated from [web](../web/). Edit the sources and rebuild.

## 中文使用说明

第一次打开建议先完成默认的 20 分钟练习。先讲解思路，再看提示或参考答案。勾选独立完成的要点，保存后试答追问。题库支持中英文关键词、方向、公司和复习状态组合筛选。练习题由笔记主题延伸而来，公司分类仅用于导航。

复习队列依次优先选择到期题、新题和还没到期的题。同分组内尽量覆盖不同方向。未满 3 项时次日复习，连续满分时按 3、7、14、30 天安排。同一天重复满分不会延长间隔。自评只用于安排练习。

网页仅在本地记录各题最近一次自评、复习级别和日期，作答草稿刷新即清空。需要保留草稿时单独下载。进度页可以导出和恢复 JSON 备份，导入前请确认是否覆盖现有记录。离线文件模式下浏览器可能禁用本地存储，请在关闭页面前导出。
