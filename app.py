from pathlib import Path
import json

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/"case_aggregates.json").read_text(encoding="utf-8"))

st.set_page_config(page_title="APL Logistics | Profitability Intelligence",page_icon="◈",layout="wide")
st.markdown("""<style>
.block-container{padding-top:1.7rem}.tag{color:#087f8c;letter-spacing:.12em;font-size:.73rem;font-weight:750;text-transform:uppercase}
div[data-testid="stMetric"]{background:#f3f7fb;border:1px solid #dae4ee;border-radius:.65rem;padding:.75rem;color:#172a46}
div[data-testid="stMetric"] [data-testid="stMetricLabel"]{color:#485d77}
</style>""",unsafe_allow_html=True)
TEAL,BLUE,RED="#087f8c","#58738d","#b64857"
NAVY="#172a46"
NAMES={"segment":"Segment","market":"Market","category":"Category","product":"Product","region":"Region","country":"Country","Band":"Discount band",
       "Sales":"Net sales","Gross":"Gross sales","Profit":"Recorded profit","Discount":"Recorded discount",
       "Records":"Item records","Customers":"Customer count","Margin":"Weighted margin (%)","Rate":"Discount (%)"}
NUM=["Records","Gross","Sales","Profit","Discount"]
def money(x,short=False):
    if short and abs(x)>=1e6:return f"{x/1e6:,.2f}M"
    if short and abs(x)>=1e3:return f"{x/1e3:,.1f}k"
    return f"{x:,.2f}"
def margin(profit,sales):return 100*profit/sales if sales>0 else None
def formatted(x):return "—" if x is None else f"{x:.2f}%"
def table_data(key):
    d=pd.DataFrame(P[key]); return add_margin(d)
def add_margin(d):
    d=d.copy()
    if "Sales" in d: d["Margin"]=d.Profit.div(d.Sales.where(d.Sales.gt(0))).mul(100)
    return d
def hoverbar(t,key,measure="Profit",height=340):
    t=t.sort_values(measure)
    point=t[["Records","Sales","Profit","Margin"]].fillna(0).to_numpy()
    fig=go.Figure(go.Bar(y=t[key],x=t[measure],orientation="h",
          marker_color=[TEAL if x>=0 else RED for x in t[measure]],customdata=point,
          hovertemplate="%{y}<br>Records %{customdata[0]:,.0f}<br>Sales %{customdata[1]:,.2f}<br>Profit %{customdata[2]:,.2f}<br>Margin %{customdata[3]:.2f}%<extra></extra>"))
    fig.update_xaxes(title=NAMES.get(measure,measure),gridcolor="#e6edf4")
    chart(fig,height)
def chart(fig,height=350):
    fig.update_layout(height=height,paper_bgcolor="white",plot_bgcolor="white",margin=dict(l=15,r=16,t=24,b=27),
                      font=dict(color=NAVY),legend=dict(orientation="h",y=1.08))
    st.plotly_chart(fig,width="stretch",theme=None,config={"displaylogo":False})
def show(d,cols=None):
    if d.empty:
        st.info("No publishable groups match these settings.")
        return
    display=d if cols is None else d[cols]
    display=display.rename(columns=NAMES)
    number={NAMES.get(c,c):st.column_config.NumberColumn(format="localized") for c in ["Sales","Gross","Profit","Discount","Margin","Records","Customers"] if c in d}
    st.dataframe(display,width="stretch",hide_index=True,column_config=number)
def overview_cards(k):
    a,b,c,d=st.columns(4)
    a.metric("Recorded net sales",money(k["Sales"],True))
    b.metric("Recorded profit",money(k["Profit"],True))
    c.metric("Weighted margin",formatted(margin(k["Profit"],k["Sales"])))
    d.metric("Item records",f'{k["Records"]:,}')
def public_table_note():
    st.caption("Small groups are withheld. Shown groups may not add back to the full case total.")
def total(d):
    return {col:float(d[col].sum()) for col in NUM}

with st.sidebar:
    st.markdown("### APL Logistics case")
    view=st.radio("Dashboard section",["Case results","Customers","Products & categories","Markets & regions","Discount analysis","Methodology"],key="view")
    st.divider()
    st.caption("Source: Unified Mentor case data. Filters work on the grouped figures in each section.")
st.markdown('<div class="tag">Unified Mentor · Supply chain analytics case study</div>',unsafe_allow_html=True)
st.title("Profitability Intelligence")
st.caption("Recorded case figures in dataset units. Individual transactions and customer identifiers are not published.")
if view=="Case results":
    st.subheader("Official case results")
    s=st.radio("Order-status scope",["All recorded statuses","Complete + closed only"],horizontal=True,key="scope")
    agg=P["overview"] if s=="All recorded statuses" else P["complete_closed"]
    overview_cards(agg)
    st.caption(f'{agg["Customers"]:,} distinct customer keys counted in this scope. Item records are not distinct orders.')
    if s=="All recorded statuses":
        t=table_data("markets")
        a,b=st.columns([1.05,1])
        with a:
            st.markdown("**Recorded profit by market**")
            hoverbar(t,"market")
        with b:
            st.markdown("**Market comparison**")
            show(t.sort_values("Sales",ascending=False),["market","Sales","Profit","Margin","Records"])
        st.markdown("Europe recorded the most profit. Pacific Asia held **7.43M** in recorded net sales at an **11.54%** margin.")
    else:
        st.info("This narrower view is a status sensitivity check, not proof of settled payments. Other sections use all recorded statuses.")
    with open(ROOT/"research-paper.pdf","rb") as f:
        st.download_button("Download research paper",f,"research-paper.pdf","application/pdf")

elif view=="Customers":
    st.subheader("Customer contribution")
    seg=table_data("segments")
    st.markdown("**Customer segments**")
    show(seg.sort_values("Profit",ascending=False),["segment","Customers","Records","Sales","Profit","Margin"])
    group=st.selectbox("Customer segment",["All segments"]+sorted(P["segments"][i]["segment"] for i in range(len(P["segments"]))),key="customer_segment")
    st.markdown("**Customer value tiers**")
    show(add_margin(pd.DataFrame(P["customer_tiers"][group])),["Tier","Customers","Records","Sales","Profit","Margin"])
    st.markdown("**Highest- and lowest-profit customer groups**")
    show(add_margin(pd.DataFrame(P["customer_cohorts"][group])),["Cohort","Customers","Sales","Profit","Margin"])
    st.caption("Each rank group combines 100 customers. Individual rankings and customer keys stay private. Tiers are recomputed within each displayed segment.")
    public_table_note()

elif view=="Products & categories":
    st.subheader("Product and category performance")
    cats=table_data("categories").sort_values("Profit",ascending=False)
    rows=table_data("products")
    cat=st.selectbox("Category",["All publishable categories"]+sorted(cats.category.tolist()),key="product_cat")
    if cat!="All publishable categories":rows=rows[rows.category.eq(cat)]
    options=sorted(rows["product"].unique().tolist())
    if st.session_state.get("selected_products"):
        allowed=[x for x in st.session_state.selected_products if x in options]
        if allowed!=st.session_state.selected_products:st.session_state.selected_products=allowed
    chosen=st.multiselect("Product",options,key="selected_products")
    if chosen:rows=rows[rows["product"].isin(chosen)]
    t=table_data("category_market")
    if cat!="All publishable categories":t=t[t.category.eq(cat)]
    else:t=t[t.category.isin(cats.head(14).category)]
    st.markdown("**Category × market weighted margin**")
    if not t.empty:
        matrix=t.pivot(index="category",columns="market",values="Margin")
        hm=go.Figure(go.Heatmap(z=matrix.to_numpy(),x=matrix.columns,y=matrix.index,
                             colorscale=[[0,RED],[.5,"#eaf1f7"],[1,TEAL]],zmid=0,colorbar=dict(title="%"),
                             hovertemplate="%{y}<br>%{x}: %{z:.2f}%<extra></extra>"))
        chart(hm,385)
    else:st.info("No market cells meet the publication thresholds for this category.")
    st.markdown("**Recorded product profitability**")
    show(rows.sort_values("Sales",ascending=False),["product","category","Records","Sales","Profit","Margin"])
    st.caption("Products can have negative recorded profit even when their category totals are positive.")
    public_table_note()

elif view=="Markets & regions":
    st.subheader("Geographic profitability")
    markets=table_data("markets")
    chosen=st.selectbox("Market",["All publishable markets"]+sorted(markets.market.tolist()),key="geo_market")
    level=st.radio("Breakdown",["Region","Country"],horizontal=True,key="geo_level")
    key="region" if level=="Region" else "country"
    rows=table_data("regions" if key=="region" else "countries")
    if chosen!="All publishable markets":rows=rows[rows.market.eq(chosen)]
    if key=="region":
        opts=sorted(rows.region.unique())
        if st.session_state.get("regions"):st.session_state.regions=[x for x in st.session_state.regions if x in opts]
        picked=st.multiselect("Region",opts,key="regions")
        if picked:rows=rows[rows.region.isin(picked)]
    rows=rows.sort_values("Sales",ascending=False)
    if not rows.empty:
        t=rows.head(12).assign(Group=lambda x:x[key]+" · "+x.market)
        hoverbar(t,"Group",height=440)
    show(rows,["market",key,"Records","Sales","Profit","Margin"])
    public_table_note()

elif view=="Discount analysis":
    st.subheader("Discount impact analysis")
    rates=table_data("rates").sort_values("Rate")
    lo,hi=st.slider("Recorded discount rate (%)",int(rates.Rate.min()),int(rates.Rate.max()),(int(rates.Rate.min()),int(rates.Rate.max())),key="discount_range")
    filtered=rates[rates.Rate.between(lo,hi)]
    if filtered.empty:
        st.info("No recorded rates fall in the selected range.")
    else:
        left,right=st.columns([1.25,1])
        with left:
            st.markdown("**Recorded rates and weighted margin**")
            f=go.Figure(go.Scatter(x=filtered.Rate,y=filtered.Margin,mode="lines+markers",line=dict(color=TEAL),
                                   hovertemplate="Discount %{x:.0f}%<br>Margin %{y:.2f}%<extra></extra>"))
            f.update_xaxes(title="Recorded discount (%)",gridcolor="#e6edf4");f.update_yaxes(title="Weighted margin (%)",gridcolor="#e6edf4")
            chart(f)
        with right:
            st.markdown("**Discounted versus undiscounted**")
            comp=[]
            for n,g in [("No discount",filtered[filtered.Rate.eq(0)]),("Discounted",filtered[filtered.Rate.gt(0)])]:
                if not g.empty:comp.append({"Comparison":n,**total(g)})
            show(add_margin(pd.DataFrame(comp)),["Comparison","Records","Sales","Profit","Margin"])
            st.caption("An observed difference in margins does not establish that discounts caused it.")
        st.divider()
        st.markdown("#### What-if discount change")
        pp=st.slider("Change to each selected discount (percentage points)",-15.0,15.0,0.0,.5,key="scenario_pp")
        base=total(filtered)
        changed_rate=(filtered.Rate+pp).clip(0,95)
        shift=float((filtered.Gross*(changed_rate-filtered.Rate)/100).sum())
        ns,pr=base["Sales"]-shift,base["Profit"]-shift
        a,b,c=st.columns(3)
        a.metric("Scenario net sales",money(ns,True))
        b.metric("Scenario profit",money(pr,True),None if pp==0 else f"{-shift:+,.0f}")
        c.metric("Scenario margin",formatted(margin(pr,ns)))
        st.caption("The calculation uses actual grouped sales at each observed discount rate. It holds quantities and implied costs fixed. This is a what-if calculation, not a forecast.")

else:
    st.subheader("Method and coverage")
    st.markdown("""- **Net sales:** recorded order-item totals after discounts.
- **Profit:** the recorded profit field, summed over supplied item records.
- **Weighted margin:** total recorded profit divided by total net sales, not an average of row percentages.
- **Customer value:** recorded profit grouped by segment and value tier. The highest and lowest rank groups contain 100 customers each; the public app never publishes individual customer identifiers.
- **Privacy:** every released breakdown cell clears 80 item records and 30 distinct customers; complementary cells can be withheld too. There are no raw rows in the public repo.
- **Coverage:** no order dates, unique order IDs, currency code, or freight-cost field were provided. The report does not invent a time trend, distinct-order count, or FX conversion.
- **Interpretation:** recorded figures are from the fellowship case and include non-final statuses unless labeled otherwise. They are not audited APL financial results.""")
    with open(ROOT/"research-paper.pdf","rb") as f:
        st.download_button("Download research paper",f,"research-paper.pdf","application/pdf")

