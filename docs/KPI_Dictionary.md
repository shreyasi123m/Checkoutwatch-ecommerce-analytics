# CheckoutWatch AI | KPI dictionary
GlowCart · Daily monitoring · Synthetic data

Each funnel.csv row represents one date and method. Sum counts across methods before dividing. For a method comparison, restrict both counts to that method. A zero denominator means unavailable. Display rates as percentages to two decimals and retain full precision in calculations.

| Metric | Calculation | Decision or limitation |
|---|---|---|
| Conversion rate | paid ÷ sessions | Measures overall purchasing. Review below 4%. |
| Payment success rate | paid ÷ attempts | Measures payment completion. Review below 85%. |
| Checkout attempt rate | attempts ÷ sessions | Shows progression to a payment attempt. Earlier checkout starts are unobserved. |
| Payment failure rate | (attempts − paid) ÷ attempts | Includes timeouts. Check that failure and success sum to 100%. |
| Timeout rate | timeouts ÷ attempts | Compare across methods to prioritise investigation. |
| Estimated revenue at risk | Estimated missed orders × assumed average order value | For a payment incident, missed orders = max(0, attempts × baseline payment success − paid). Label as scenario exposure. No observed order values. |
| Mean time to detection (MTTD) | Average of first detection time minus onset across matched incidents | Report minutes and count missed incidents separately. Requires timestamps absent from daily data. |

## Reference rules
The simulation permits at most one attempt per session and treats each paid session as one order. Conversion therefore equals checkout attempt rate times payment success rate.

Below 1,000 sessions or 100 attempts, review volume separately. After 56 warm-up days, use at least six valid days among the previous eight matching weekdays. An eligible rate triggers a decline alert if below its floor or if its Z-score is below −2 and the drop reaches 0.5 percentage points for conversion or 2 points for payment success. With zero spread, only the floor applies. These are demonstration choices.

## Reconciliation example
3 October 2026 · 9,714 sessions · 739 attempts · 485 paid · 201 timeouts. Conversion 4.99%, payment success 65.63%, attempt rate 7.61%, failure rate 34.37%, timeout rate 27.20%.

Sources · Project roadmap, funnel.csv, daily.csv, kpis.sql and monitor.py.
