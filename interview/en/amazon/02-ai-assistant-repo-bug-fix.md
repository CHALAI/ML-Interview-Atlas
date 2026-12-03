# Amazon Interview Prep · 02 AI-Assisted Repository Debugging

[Related practice and self-checks](../study/05-interview-practice.md#4-simulate-the-assessment-format-youve-confirmed)

**SWE / MLE · Medium · Online assessment.** The latest report listed in the source material is dated September 30, 2026. It describes a roughly 60-minute debugging exercise in an existing codebase. To practice, use a small project with a README, tests, and two or three bugs. Work from a failing assertion back to the first point where the behavior diverges from what the code promises.

## A 60-minute workflow

| Time | What to do |
| --- | --- |
| 0–5 minutes | Read the README for the commands to start, test, and submit the project. Find the entry point and tests relevant to the prompt, then run the baseline. |
| 5–15 minutes | Pick a reproducible failure and record the input, expected behavior, and actual result. Determine whether the environment fails to start, the interface returns the wrong response, or a state change fails to persist. |
| 15–50 minutes | Follow the call chain to the earliest point where behavior diverges from the contract. Fix one issue at a time based on the evidence. Run the relevant test first, then the module's tests. Several failures can have the same root cause, and one failure can hide others. |
| 50–60 minutes | Run the full test suite again, manually check the interactions specified in the prompt, review the diff, and submit as required by the environment. |

If the environment has an AI panel, give it one failing assertion, the smallest input that reproduces it, and the function you are inspecting. If it can see only the current file, switch to the relevant call sites and trace the behavior one layer at a time. A practice prompt could be “The update endpoint returns the new title, but reading the same draft again returns the old title. Identify the call responsible for writing the change to storage and the assertion that would tell me whether the change was saved.” Review the patch yourself and run the tests.

## Practice exercise · A renamed draft reverts after refresh

In this practice exercise, `PATCH /drafts/7` updates only the title and returns status 200 with the new title on success. The body of an existing draft must be preserved. An ID that does not exist returns 404. The browser updates the title from the response, then reads the draft through `GET /drafts/7` when the page is refreshed.

1. **Reproduce the bug.** Seed the test database with a draft, call PATCH, and make a separate GET request. Assert the PATCH status and response and the GET title and body. If only the GET assertions fail, read from the test database directly to see whether the issue is in persistence or the read path.
2. **Find and fix the cause.** Trace the route through the update service and into the storage layer. Suppose the existing code reads the old draft and constructs the new value, then omits the write. Use the existing save interface and the project's transaction conventions to persist the update before returning success.
3. **Check for regressions.** Rename the same draft twice and verify that the next read returns the second title and the original body. Check that a failed write follows the existing error contract and that an unknown ID does not create a draft. Finally, rename the draft in the UI and refresh the page.

**Repeatable test fixture.** Start with `{"title": "Old title", "body": "Keep this body"}`. After renaming the draft, a separate read should return `{"title": "New title", "body": "Keep this body"}`. If PATCH returns the new value and storage contains it, yet GET returns the previous value, check what GET reads and whether it uses a cache. Share those observations with the interviewer to explain why you changed that layer.

Summarize the failure in four sentences covering the failing assertion, where the root cause was, what you changed, and which check confirms the fix.

Previous exercise → [01 · Service Shutdown and Topological Sort](01-service-shutdown-topological-sort.md).
