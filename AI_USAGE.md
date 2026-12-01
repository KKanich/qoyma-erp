# AI use in Qoyma ERP

| Tool | Work it helped with | Team decision and verification |
| --- | --- | --- |
| Claude | Drafted parts of the daily sales report, Excel export, user guide and acceptance scenario. | The requirements lead defined the report criteria and checked the workbook in Excel. The team corrected the number formats and chart, then repeated the export step. [Acceptance results](docs/uat_scenario.md) · [Defect record](docs/uat_defects.md) |
| OpenAI Codex | Helped implement atomic stock receipt posting. | A delivery must increase stock exactly once. The integration checks post the same receipt twice and verify its balance. They also cover receipts created before the posting marker existed. [Receipt checks](src/store/tests/test_receipt_integration.py) |
| OpenAI Codex | Helped implement inventory adjustments and reorganize the Django application. | The database lead specified that a worker discarding two cartons should enter 2. After reviewing the form, the team added visible expiry and damage actions and checked the preview against the saved audit entry. [Adjustment logic](src/store/services/adjustments.py) · [Browser journeys](qa/test_browser.py) |
| OpenAI Codex | Assisted with setup instructions, seed loading and the end-term documentation. | The team supplied the roster and contribution details. The report evidence was checked against Git history. Setup checks use an isolated database to verify the catalog and confirm that reseeding preserves existing accounts and stock. [Demo catalog](seed/products.csv) · [Seed checks](src/store/tests/test_stress.py) |
