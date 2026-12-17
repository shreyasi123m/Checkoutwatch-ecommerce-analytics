# CheckoutWatch | E-commerce incident analysis
**SQL · Python · Excel · Power BI · AI-assisted reporting**  
A simulated case study for GlowCart, a fictional online retailer.

On 30 October, 90.74% of payment attempts succeeded. That cleared the 85% minimum, but the previous eight Fridays averaged 93.11%. The 2.37 percentage-point drop warranted a closer look. A fixed threshold alone would have missed it.

## Where should the team investigate first?

| Date in 2026 | Signal | First investigation | Estimated order gap |
|---|---|---|---:|
| [3 October](pipeline/7%29%20Incident%20Reports/Scenario_INR_1500/Incident_2026-10-03.md) | UPI accounted for 196 of 201 timeouts | Payments Engineering should compare provider logs with late callbacks | 204 |
| [16 October](pipeline/7%29%20Incident%20Reports/Scenario_INR_1500/Incident_2026-10-16.md) | Only 284 of 9,775 sessions reached payment. Payment success held at 92.61% | Product Analytics should check checkout events, tracking and traffic mix | 237 |
| [30 October](pipeline/7%29%20Incident%20Reports/Scenario_INR_1500/Incident_2026-10-30.md) | Payment success fell 5.28 historical standard deviations below its Friday average | Payments Operations should check decline codes and issuer mix | 13 |

**Scenario exposure** was ₹6,81,000 at an assumed ₹1,500 per order. The calculation uses payment attempts on 3 and 30 October and sessions on 16 October. Each date contributes once, including 3 October when both KPIs triggered. The estimate covers different stages of checkout. Actual transaction values, retries and recovered orders are unavailable. On 30 October overall conversion held up, so the estimate for that date applies only to payment performance.

## From alert to investigation

[Run the offline review workflow](review.py) to turn four alerts into three incident briefs. Python checks payment-method totals and KPI calculations, then creates a browser view, Markdown reports and unsent email drafts. Expand **Inspect evidence** to compare the proposed investigation with the numbers.

**Example · 3 October** — UPI accounted for 196 timeouts, while cards accounted for five. A delay in the UPI payment path is one hypothesis. Compare provider response times and reconcile late confirmations before counting lost orders.

ChatGPT helped draft the three narratives in advance. Each one is tied to its exact evidence using a SHA-256 fingerprint. Changed records receive rule-based recommendations. A person must review each draft before sharing. No API key, paid service or mail account is required to generate the files.

## Dashboard
![Executive monitoring design reference](docs/layout-1.png)

*Design reference based on the simulated data. The interactive Power BI project is in [powerbi](powerbi). Its two pages use a fixed snapshot. Open CheckoutWatch.pbip in Power BI Desktop and select Home → Refresh. See the [investigation layout](docs/layout-2.png) and [16 DAX measures](powerbi/Measures.dax).*

## How the detector works
1. [SQLite](pipeline/kpis.sql) aggregates 196 rows by business date. Dividing summed counts prevents small payment channels from receiving disproportionate weight.
2. [Python](pipeline/monitor.py) uses 56 days for history and routes 22 October for low-volume review. That leaves 41 eligible days and 82 KPI scores. A baseline requires at least six eligible observations from the previous eight matching weekdays.
3. Flag a floor breach or a drop greater than two sample standard deviations that also clears a minimum decline of 0.5 points for conversion or 2 points for payment success. See the [KPI dictionary](docs/KPI_Dictionary.md).
4. Nine statistical outliers included two increases and three small drops. The remaining four alerts represented three incident dates. A human investigator needs logs or event data to confirm the cause.

## Reproduce the results
From the repository root, run with Python 3.10 or later. The four commands use only the standard library.

```sh
python pipeline/monitor.py
python pipeline/checks.py
python validation/reconcile.py
python review.py
```

The last command opens the review in your browser. Use `python review.py --no-browser` to print the path without opening it. Reports stay in `CheckoutWatch_Reports` under your home folder, outside the repository. Identical inputs reuse the existing report folder.

The replay regenerates daily.csv, scores.csv, evidence.json and rule-based drafts in pipeline. The tests check incident dates, low volume, duplicates and missing methods. The reconciliation script checks 980 values against a [snapshot of the completed Excel analysis](validation/excel_snapshot.csv). It compares rates to two displayed percentage decimals. Both calculations use the same synthetic source.

For deeper analysis, open [the statistical notebook](pipeline/Day_04_Statistical_Analysis.ipynb) with pandas and matplotlib or the [financial scenario notebook](pipeline/7%29%20Incident%20Reports/Day_06_Incident_Analysis.ipynb). Run each from its own folder. The latter rewrites the scenario output files.

## What the experiment established
Raising the cutoff from two to three standard deviations reduced raw outliers from nine to four while retaining the same three dates. Raising the minimum payment decline to three points missed 30 October. The three planted cases are too few to justify changing production thresholds. A next test would use unseen weeks with independently labelled incidents.

## Scope and attribution
This is a daily historical replay. The [requirements](docs/Business_Requirements.md) include future notification and review steps. The optional [AI prompt](pipeline/prompt.txt) and API code are untested. Live AI reporting, automated email and measured detection-time savings remain outside the demonstrated results. AI assisted with the reference code, report scaffolding and documentation. The project includes hands-on Excel reconciliation, SQL analysis, threshold experiments and Power BI exploration.
