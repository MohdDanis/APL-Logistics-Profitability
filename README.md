# APL Logistics | Profitability Intelligence

**Unified Mentor Data Analyst Fellowship · Case study · Python · Streamlit**

[**Open live dashboard →**](https://mohddanis-apl-profitability.streamlit.app/) · [Research paper](research-paper.pdf) · [Executive summary](APL-Executive-Summary-Dec18-review.pdf)

## Project overview

Which customers, products and markets actually make money, and where do discounts erode margins? This case study analyzes **180,519 item records** and compares customer cohorts, product categories, markets and discount patterns through an interactive Streamlit dashboard.

| Metric | All recorded statuses |
| --- | ---: |
| Item records | 180,519 |
| Recorded net sales | 33.05 million |
| Recorded profit | 3.97 million |
| Profit margin | 12.00% |

## Key findings

- Filtering to completed and closed records reduces the dataset to 79,107 item records and changes the margin to **12.29%**; scope matters when comparing KPIs.
- The Pacific Asia market earned approximately **11.54 profit per 100 in net sales**, below the overall margin but still profitable.
- Discounted items had lower overall margin; a higher discount did not consistently mean a lower margin across groups.

## Dashboard and analysis

- Overall profitability, category and product comparisons
- Markets and regions
- Customer cohort profitability
- Discount patterns and a fixed-volume accounting what-if

Recorded net sales are after discounts; margin is recorded profit divided by net sales. Currency is unspecified, and there are no order dates, so charts are cross-sectional. The what-if is not a forecast. These are fellowship case figures, not audited APL financial results.

## Reproducibility and privacy

The public project uses fixed, privacy-preserving aggregate tables from the assigned case. Small groups are withheld. No customer keys, names, transaction rows or direct private source links are published. Customer rank views combine 100 customers per cohort; individual rankings remain in the private evaluator package. The educational case study was prepared with AI assistance and reviewed by Mohd Danish.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Project files

| File | Purpose |
| --- | --- |
| [app.py](app.py) | Streamlit application |
| [case_aggregates.json](case_aggregates.json) | Public aggregate dataset |
| [research-paper.pdf](research-paper.pdf) | Research paper |
| [APL-Executive-Summary-Dec18-review.pdf](APL-Executive-Summary-Dec18-review.pdf) | Government stakeholder executive summary |
| [requirements.txt](requirements.txt) | Python dependencies |
