# CheckoutWatch AI | Business requirements
GlowCart · Fictional e-commerce case study · Day 1 · Draft for review

## Decision and users
When orders decline, Operations needs to identify where customers stopped progressing and which team should investigate. Payments Engineering checks payment failures and timeouts. Product Analytics checks declines before payment and requests traffic or checkout evidence. Management reviews estimated exposure and prioritises investigation. These are proposed roles for the simulation.

## Scope and requirements
1. Validate daily counts for Card and UPI. Reject duplicate date–method pairs, missing methods and impossible counts. Route low volumes for review.
2. Aggregate counts before calculating rates. Compare conversion and payment success with fixed floors and prior matching weekdays. Keep the date under review out of its baseline.
3. Group affected metrics into one incident per day. Show actual and expected performance, method-level evidence, suggested owner and missing information.
4. In later phases, generate an AI draft, test duplicate-safe email notifications and display incidents in two Power BI pages. Humans verify causes and decide corrective action.

The current prototype replays 98 synthetic days. Live monitoring, confirmed financial losses and automatic remediation are outside this test.

## Acceptance criteria
- Excel and daily.csv agree on counts and rates to two displayed percentage decimals for 3, 16 and 30 October 2026. Validate counts first to catch offsetting errors.
- The supplied replay flags those three dates, including 30 October when payment success exceeds the 85% floor. Recheck after any threshold change.
- A repeated notification test delivers one message per incident ID. Reports distinguish evidence from hypotheses and flag unavailable inputs. These integration checks remain pending.

## Evidence limits
The source lacks order values, incident timestamps, gateway logs and checkout events. Use clearly labelled simulations for financial and timing exercises. The three planted cases cannot establish production accuracy.

Sources · Project roadmap, funnel.csv, kpis.sql, monitor.py and daily.csv.
