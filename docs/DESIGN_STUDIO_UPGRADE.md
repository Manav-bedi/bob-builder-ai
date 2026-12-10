# v0.1.1 — Design Studio upgrade

This patch implements the visual/optimization work scheduled for December 11. Apply to the v0.1.0 baseline on a separate branch. No new dependencies. LLM integration remains separate.

## Demo sequence
1. Run tests: `python -m unittest discover -s tests -v` (16 expected).
2. Start `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload`.
3. Extract requirements from the default prompt, then generate. Family mode gives 1,200 search attempts, 744 ft² envelope, ₹13,39,200 illustrative cost, 620 ft² room area, 16.67% corridor area, five windows, six doors including entrance.
4. Select different ranked alternatives and open the score explanation. Show the different wing split and room dimensions.
5. Open 3D furnished model: drag, scroll, full-height walls, reset. Show that door/window/furniture geometry is shared with the 2D view. Download the SVG.
6. Compare Draft footprint and corrected rule table; switch Budget mode and regenerate (671.46 ft² and ₹12,08,628 at ₹1,800/ft²).
7. Test a 40 × 60 ft plot, three bedrooms and two bathrooms, with parking. Test a 20 × 25 ft plot with four bedrooms and three bathrooms to demonstrate infeasible handling.

## Method
The search enumerates unique room-type sequences, corridor splits, and five width ratios (40:60 through 60:40). It filters using illustrative dimensional minima and assigns spare depth by room-type weights. Ranking subtracts entry, adjacency, access and aspect-ratio penalties from 100 (clamped at zero). A score is heuristic, not an architectural certification. A common geometry module creates walls, openings and furniture for both SVG and an orthographic Canvas renderer. Each selected plan exports as JSON or SVG.

## Verification and limitations
16 unit/API tests passed. Browser smoke checks passed in Chromium with HTML/CSS/JS loaded inline and browser API requests forwarded to FastAPI TestClient, because direct browser navigation was blocked in the testing environment. Test real localhost on your laptop before evaluation. The Canvas renderer uses depth-sorted projected faces; some views can have approximate occlusion. Furniture is schematic and clearances, wall thickness, structural design and statutory rules are not validated. This is not Three.js, a walkthrough, an LLM or a trained model. The sample rule set and cost rates remain illustrative. Screenshots and test results in the original docs folder refer to the v0.1.0 baseline; use the updated screenshots supplied separately for this release.
