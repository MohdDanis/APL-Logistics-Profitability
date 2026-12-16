# APL Logistics | Profitability Intelligence

Unified Mentor Data Analyst Fellowship project by Mohd Danish.

- [Research paper (PDF)](research-paper.pdf): exploratory analysis, findings and recommendations.
- app.py: Streamlit. Case results shows approved aggregate case findings; other pages demonstrate the same workflow on fully fabricated transaction records.
- requirements.txt: application dependencies.

## Run locally

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

## Analysis and limits

Reconcile sales, discount and profit; compare weighted margin by customer, category and market; test mechanical changes in discounts at fixed volume. No date trend is claimed: the case file has no order date. Discount associations are descriptive, not causal. This is an educational case, not audited company reporting.

The original case file, row-level extract, customer identifiers, and private access links are not included.
