# APL Logistics | Profitability Intelligence

Unified Mentor Data Analyst Fellowship case study by Mohd Danish.

- [Live dashboard](https://mohddanis-apl-profitability.streamlit.app/)
- [Research paper (PDF)](research-paper.pdf)
- [Executive summary for government stakeholders (PDF)](APL-Executive-Summary-Dec18-review.pdf)

The dashboard uses real aggregate findings from the official case. It compares customer groups, category and product performance, markets, regions, and discounts. The discount what-if is a fixed-volume accounting calculation, not a forecast.

The public project contains fixed aggregate tables. Small groups are withheld, and no customer key, name, transaction row, or direct private source link is published. Customer rank views combine 100 customers per cohort. Individual rankings remain in the private evaluator package.

Recorded net sales are after discounts; margin is recorded profit divided by net sales. Currency is unspecified. The source has no order dates, so charts are cross-sectional. These are fellowship case figures, not audited APL financial results.

## Run it locally

    python -m pip install -r requirements.txt
    python -m streamlit run app.py
