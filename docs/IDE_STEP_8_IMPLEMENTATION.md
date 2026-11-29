# IDE Step 8 — catalog picker

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-20.**

Previously, adding catalog hardware required typing its category and ModelRef ID.
The authoring panel now includes **Browse catalog products**, which reads the selected
repository and adds the chosen product to the draft as a fixed component.

## Try it

Save your project before refreshing. Restart the backend, reload http://127.0.0.1:8765,
and connect using your session token. Use the existing startup instructions in
[Step 7](IDE_STEP_7_IMPLEMENTATION.md).

1. Click Author a computer, or Open project.
2. Select starter-json in Validation setup (or starter-mongo if your local Mongo
   service and configured snapshot are available).
3. Expand **Browse catalog products** and click **Load catalog**.
4. Choose a Product category, optionally enter a name, product ID or manufacturer
   in Product search, and click **Search products**. Results show ten products per
   page; Previous products and Next products navigate the matches.
5. Click a product to load its full specifications.
6. Enter a **New instance name**, such as MainCPU, and click **Add selected product**.
7. Click Apply draft, then Validate computer. Save project to retain editable work,
   or Download DSL for source output.

Category and ModelRef come from the product. The instance name belongs to your local
computer, so it must be a valid non-reserved identifier and unique among components.
The same product can be added more than once using different instance names.
Pending component-form edits must be saved/discarded before adding a picked product.

Catalog and filter changes clear selected product details and stale results. Reload
catalog if its snapshot changes. If MongoDB is unavailable, the picker reports an
error and retains the draft; configure the service or select starter-json and reload.
Changing repositories does not rewrite ModelRef values already stored in your draft.
Project files still do not store a catalog selection; choose the intended repository
when reopening and validating them.

## Implementation and boundaries

Added picker.js (checked product-to-component conversion) and picker-ui.js (search,
pagination, details and authoring integration). Updated HTML/styles, shared control
disabling, and fixed static asset routes. Existing category/model APIs supply all data;
no new catalog endpoints, database writes, credentials or schema migration were needed.
Search/detail requests use the category response's snapshot to reject changed data.
Values render as text. API requests use the existing session authentication and job gate.

The project format and frozen DSL/AST/engine remain unchanged. Products remain reusable
catalog records; draft components are local declarations. This picker does not filter
for compatibility or create rules. Synthetic examples remain clearly illustrative.
Inline authoring remains available; catalog browsing does not limit extensible categories.

Tests and limitations are in [verification](IDE_STEP_8_VERIFICATION.md). No new
dependencies, commit, push or freeze. Review ZIP: ide_step_8_review.zip.
Stop before further work, including configuration/bundle authoring, until approved.
