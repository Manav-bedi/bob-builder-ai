# Phase-I evaluation walkthrough

## Demonstration (5–7 minutes)

1. Start the server and open the browser dashboard. Show the project objective: a requirement-driven residential decision-support pipeline.
2. Extract the sample text, confirm the structured fields, then generate plans. Explain regex-based extraction is the Phase-I baseline, not an LLM.
3. Show the alternatives and change the room count or plot dimensions to demonstrate that geometry is computed rather than a fixed drawing. Return to the sample for the next steps.
4. Click Draft footprint. With 1 ft initial setbacks, the draft envelope is 28 x 48 ft (1,344 ft²; 89.6% coverage). Explain the six demonstration-rule failures.
5. Show the corrected plan: 24 x 31 ft, front clearance 16 ft, other setbacks 3 ft, and coverage 49.6%. All six configured checks pass. This is not municipal certification.
6. Click 3D massing and move the rotation and view-height sliders. Explain both views use the same geometry data; this is a projected conceptual model, not a full walkthrough.
7. Explain the cost: 744 × ₹1,800 = ₹13,39,200. Switch to Budget mode to show a smaller feasible candidate. Export JSON.
8. Open /docs, demonstrate POST /api/generate or /api/parse, and run the regression tests in the terminal.

## Discussion questions

**Where is AI?** Phase I implements an explainable symbolic NLP and search baseline. A future LLM can extract the same schema, and later learned generators can use the same geometry/rule validator. Do not claim a neural model is already trained or integrated.

**How do you prevent overlaps?** Rooms are allocated to disjoint strips in two wings, each adjacent to the corridor. Minimum dimensions and available wing depth are checked before allocation. Tests check pairwise intersections and plot containment.

**What does the score measure?** A heuristic proximity penalty based on entry-to-living distance, kitchen/living separation and bedroom-to-bathroom separation. It is not a model accuracy measure or a compliance percentage.

**How is correction performed?** The initial envelope is measured against demonstration setback, coverage and parking-depth constraints. The correction increases required margins and scales the rectangle when coverage is too large. The resulting envelope is rechecked before rendering alternatives.

**What is not implemented?** Verified municipal regulations, structural design, realistic walls/doors/windows, multi-storey generation, live weather, Vastu, full 3D walkthrough, database, trained ML and detailed material quantities. The rate is supplied by the user, not retrieved from a market source.

**What happens when no candidate fits?** A descriptive infeasible response with no layouts; the UI suggests a larger plot or fewer rooms. The algorithm only searches its own two-wing family.

## Test scenarios

- Standard: 30 x 50 ft, 2 bedrooms, 1 bathroom, parking, family mode.
- Budget: same inputs with budget mode; area and estimated cost decrease.
- Tight plot: 20 x 25 ft, 4 bedrooms, 3 bathrooms; no candidate is returned.
- Invalid request: 0 ft width or two floors via Swagger; HTTP 422.
- Repeat identical requests: deterministic results.

## GitHub publishing (first release)

Create an empty private repository named `bob-builder-ai` at https://github.com/new (do not initialize a README). From the extracted source root:

```powershell
git init -b main
git add .
git commit -m "feat: implement Phase-I residential planning prototype"
git remote add origin https://github.com/YOUR_USERNAME/bob-builder-ai.git
git push -u origin main
git tag -a v0.1.0 -m "Phase-I prototype"
git push origin v0.1.0
```

Authenticate using Git Credential Manager or GitHub CLI. If Git asks for identity, configure your actual name and email before committing. No private student records, credentials or report files are included in the repository. Invite your teammates through the repository settings. GitHub Actions runs the tests on push/PR. Do not manufacture prior commits or claim the remote is published until the push succeeds.

Subsequent work can use branches like `feat/llm-requirement-parser` and PRs into `main`. The source ZIP is intended for the first release, not for overwriting an existing repository without review.
