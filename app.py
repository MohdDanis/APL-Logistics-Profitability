"""APL Logistics case analysis. No direct personal identifiers."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
TEXT=["customer","segment","category","product","market","region","country","status","shipping_mode","delivery_status"]
NUM=["late_risk","ship_days","scheduled_days","item_price","quantity","gross_sales","discount","discount_rate","net_sales","profit","profit_alias","ratio_alias","net_alias"]
CLOSED=["COMPLETE","CLOSED"]
BINS=[-.0000001,0,.05,.10,.15,.20,.25,.30,.40,1.01]
LABELS=["0%","0–5%","5–10%","10–15%","15–20%","20–25%","25–30%","30–40%",">40%"]
COUNTRY_FIX={"M�xico":"México","Espa�a":"España","Rep�blica Dominicana":"República Dominicana","Turqu�a":"Turquía"}
DIM_LABEL={"customer":"Customer key","segment":"Segment","category":"Category","product":"Product","market":"Market","region":"Region","country":"Country","status":"Order status","shipping_mode":"Shipping mode","discount_band":"Discount band"}

def div_pct(a,b):
    a,b=np.asarray(a,dtype=float),np.asarray(b,dtype=float)
    with np.errstate(divide="ignore",invalid="ignore"):
        return np.where(b>0,100*a/b,np.nan)

def summarize(d,by):
    cols=[by] if isinstance(by,str) else list(by)
    t=d.groupby(cols,observed=True,dropna=False).agg(
          Records=("profit","size"),Gross_sales=("gross_sales","sum"),Net_sales=("net_sales","sum"),
          Profit=("profit","sum"),Discount=("discount","sum"),Customers=("customer","nunique"),
          Units=("quantity","sum")).reset_index()
    t["Margin_pct"]=div_pct(t.Profit,t.Net_sales)
    t["Discount_share_pct"]=div_pct(t.Discount,t.Gross_sales)
    t["Profit_per_customer"]=np.where(t.Customers>0,t.Profit/t.Customers,np.nan)
    scope_profit=d.profit.sum()
    t["Profit_share_pct"]=100*t.Profit/scope_profit if scope_profit>0 else np.nan
    return t

def totals(d):
    revenue=float(d.net_sales.sum())
    profit=float(d.profit.sum())
    gross=float(d.gross_sales.sum())
    return dict(rows=int(len(d)),gross=gross,revenue=revenue,profit=profit,discount=float(d.discount.sum()),
                customers=int(d.customer.nunique()),margin=float(div_pct(profit,revenue)),
                discount_share=float(div_pct(d.discount.sum(),gross)),
                loss_rows=int(d.profit.lt(0).sum()))

def customers(d):
    t=summarize(d,"customer")
    if t.empty:
        return t.assign(Tier=pd.Series(dtype="str"))
    positive=t.loc[t.Profit.gt(0),"Profit"]
    cutoff=positive.quantile(.9) if len(positive) else np.inf
    t["Tier"]=np.select([t.Profit.lt(0),t.Profit.eq(0),t.Profit.ge(cutoff)],["Loss-making","Break-even","Top positive decile"],
                        default="Positive core")
    return t

def scenario(d,delta_pp):
    # Preserve observed baseline exactly even when source rates and amounts are rounded.
    new=(d.discount_rate+delta_pp/100).clip(0,.95)
    new=new.where(d.discount_rate.le(.95),d.discount_rate)
    change=d.gross_sales*(new-d.discount_rate)
    sales=float((d.net_sales-change).sum());profit=float((d.profit-change).sum())
    return {"Net_sales":sales,"Profit":profit,"Margin_pct":float(div_pct(profit,sales)),
            "Discount":float((d.discount+change).sum()),"Profit_change":0.0 if delta_pp==0 else -float(change.sum())}



def make_demo():
    """Fully fabricated records; no case rows, identifiers, or product names were used."""
    r=np.random.default_rng(603)
    n=8400
    categories=np.array(["Warehouse supplies","Packing materials","Facility equipment","Route equipment","Safety stock","Handling tools"])
    markets=np.array(["Sample Americas","Sample Europe","Sample Asia","Sample Africa"])
    regions=np.array(["West cluster","Central cluster","East cluster","South cluster","North cluster","Coastal cluster","Inland cluster","Regional hub"])
    i=r.integers(0,len(categories),n); j=r.integers(0,len(markets),n); branch=r.integers(0,2,n)
    product=r.integers(1,7,n)
    gross=r.lognormal(4.8,.57,n).round(2)
    rate=r.choice([0,.02,.04,.07,.11,.15,.2,.25,.32],n,p=[.09,.115,.10,.13,.14,.14,.135,.10,.05])
    disc=(gross*rate).round(2)
    net=gross-disc
    cost=(gross*(.71+.018*i+.013*j+r.normal(0,.095,n))).round(2)
    profit=(net-cost).round(2)
    t=pd.DataFrame({"customer":[f"DEMO-{x:04d}" for x in r.integers(1,1350,n)],
                   "segment":r.choice(["Consumer","Corporate","Home Office"],n,p=[.5,.33,.17]),
                   "product":[f"{categories[x]} {y:02d}" for x,y in zip(i,product)],
                   "category":categories[i],"market":markets[j],"region":regions[j*2+branch],
                   "country":[f"Sample country {x:02d}" for x in j*4+2*branch+r.integers(1,3,n)],
                   "gross_sales":gross,"discount":disc,"discount_rate":rate,"net_sales":net,"profit":profit,
                   "status":r.choice(["COMPLETE","CLOSED","PENDING","CANCELED"],n,p=[.53,.18,.24,.05]),
                   "quantity":r.integers(1,9,n)})
    t["discount_band"]=pd.cut(t.discount_rate,BINS,labels=LABELS,include_lowest=True)
    t["discounted"]=np.where(t.discount_rate.gt(0),"Discounted","No discount")
    t["item_margin"]=100*t.profit/t.net_sales
    return t, {"financial_exclusions":0,"zero_profit_kept":int(t.profit.eq(0).sum())}

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="APL Logistics | Profitability Intelligence",page_icon="◈",layout="wide")
INK,TEAL,CORAL,SLATE="#172A46","#087F8C","#BD4758","#5B718B"
st.markdown("""<style>
.block-container{padding-top:1.65rem;padding-bottom:3rem}
.study-label{letter-spacing:.14em;color:#087F8C;font-size:.73rem;font-weight:750;text-transform:uppercase}
div[data-testid="stMetric"]{background:#F3F7FB;border:1px solid #DAE4EE;border-radius:.65rem;padding:.8rem;color:#182A45}
div[data-testid="stMetric"] [data-testid="stMetricLabel"]{color:#485D77}
[data-testid="stSidebar"]{border-right:1px solid #E0E7EF}
</style>""",unsafe_allow_html=True)

@st.cache_data(show_spinner="Checking the case dataset…")
def source(): return make_demo()

def money(x,short=False):
    if short and abs(x)>=1e6:return f"{x/1e6:,.2f}M"
    if short and abs(x)>=1e3:return f"{x/1e3:,.1f}k"
    return f"{x:,.2f}"

def percent(x):return "Not available" if pd.isna(x) else f"{x:,.2f}%"

def styled(fig,ht=390):
    fig.update_layout(height=ht,margin=dict(l=18,r=20,t=22,b=22),font=dict(color=INK),plot_bgcolor="white",paper_bgcolor="white",
                      legend=dict(orientation="h",yanchor="bottom",y=1.03,x=0),hoverlabel=dict(namelength=-1))
    fig.update_xaxes(gridcolor="#E6EDF4",zerolinecolor="#C3CDDA")
    fig.update_yaxes(gridcolor="#E6EDF4",zerolinecolor="#C3CDDA")
    return fig

def chart(fig,ht=390):
    st.plotly_chart(styled(fig,ht),width="stretch",theme=None,config={"displaylogo":False})

def profit_bars(t,k,ht=390):
    t=t.sort_values("Profit")
    fig=go.Figure(go.Bar(orientation="h",x=t.Profit,y=t[k],customdata=t[["Net_sales","Margin_pct","Records"]].to_numpy(),
            marker_color=np.where(t.Profit.ge(0),TEAL,CORAL),
            hovertemplate="%{y}<br>Profit %{x:,.2f}<br>Net sales %{customdata[0]:,.2f}<br>Margin %{customdata[1]:.2f}%<br>Records %{customdata[2]:,.0f}<extra></extra>"))
    fig.update_xaxes(title_text="Recorded profit (dataset units)")
    chart(fig,ht)

def tab(t,colset=None):
    show=t if colset is None else t[colset]
    show=show.rename(columns={**DIM_LABEL,"Net_sales":"Net sales","Gross_sales":"Gross sales","Margin_pct":"Margin (%)",
         "Discount_share_pct":"Discount / gross (%)","Profit_per_customer":"Profit / customer","Profit_share_pct":"Profit share (%)"})
    formats={k:st.column_config.NumberColumn(format="localized") for k in
        ["Net sales","Gross sales","Profit","Discount","Margin (%)","Discount / gross (%)","Profit / customer","Profit share (%)"]}
    st.dataframe(show,width="stretch",hide_index=True,column_config=formats)
    return show

def csv_button(df,label,file):
    st.download_button(label,df.to_csv(index=False).encode("utf-8-sig"),file,"text/csv",key=file)

df,checks=source()
p={"counts":{"source_rows":len(df)}}
st.sidebar.markdown("### APL Logistics case")
view=st.sidebar.radio("Dashboard section",["Case results","Overview","Customers","Products & categories","Discount lab","Markets & regions","Methodology"],key="view")
st.sidebar.divider()
st.sidebar.caption("Filters apply to fabricated records only. Blank means all values.")
scope=st.sidebar.radio("Order-status scope",["All recorded statuses","Complete + closed only"],key="scope")
d=df[df.status.isin(CLOSED)] if scope.startswith("Complete") else df
dims=[("segment","Customer segment"),("category","Category"),("product","Product"),("market","Market"),("region","Region")]
for c,lab in dims:
    choices=sorted(d[c].dropna().unique().tolist())
    # Upstream filters are applied first. Drop stale downstream choices safely.
    key="filter_"+c
    clean=[v for v in st.session_state.get(key,[]) if v in choices]
    if key in st.session_state and clean!=st.session_state[key]:
        st.session_state[key]=clean
    chosen=st.sidebar.multiselect(lab,choices,key=key)
    if chosen:d=d[d[c].isin(chosen)]
dr=st.sidebar.slider("Discount rate (%)",0,100,(0,100),key="discount_range")
d=d[d.discount_rate.mul(100).between(*dr)]
st.sidebar.caption(f"{len(d):,} item records in this view")

st.markdown('<div class="study-label">Unified Mentor · Supply chain analytics case study</div>',unsafe_allow_html=True)
st.title("Profitability Intelligence")
st.caption("Unified Mentor internship case • aggregate findings and a labelled synthetic demo")
if view=="Case results":
    st.subheader("Official case: aggregate findings")
    a,b,c,e=st.columns(4)
    a.metric("Recorded net sales","33.05M")
    b.metric("Recorded profit","3.97M")
    c.metric("Weighted margin","12.00%")
    e.metric("Item records","180,519")
    st.caption("All recorded statuses, in dataset units. These observations come from the research paper, not the generated demo.")
    st.markdown("**Europe** recorded the most profit. **Pacific Asia** generated 7.43M in net sales but an 11.54% margin, below the case baseline.")
    st.markdown("**Discounted versus undiscounted records:** 11.93% versus 13.09% weighted margin. This is an observed difference, not a causal estimate.")
    st.info("No source records or customer identifiers are deployed. Select another module in the sidebar to test the workflow with fabricated records. Those filters do not change the case totals above.")
    with open(HERE/"research-paper.pdf","rb") as f:
        st.download_button("Download the case research paper",f,"research-paper.pdf","application/pdf")
    st.stop()
st.warning("Synthetic demo only. Every record and figure below is generated for testing; do not cite these as official case findings.")
if d.empty and view!="Methodology":
    st.warning("No item records match these filters. Widen the discount range or clear a selection.")
    st.stop()
if not d.empty:
    k=totals(d)
    a,b,c,e=st.columns(4)
    a.metric("Recorded net sales",money(k["revenue"],True),help="Sum of post-discount line totals.")
    b.metric("Recorded profit",money(k["profit"],True),help="Sum of the supplied line-level profit field.")
    c.metric("Weighted margin",percent(k["margin"]),help="Profit divided by post-discount sales.")
    e.metric("Customer keys",f"{k['customers']:,}",help="Distinct pseudonymous customer identifiers.")
    st.caption(f"{k['rows']:,} item records · Gross sales {money(k['gross'],True)} · Discounts {money(k['discount'],True)} · {scope}")

if view=="Overview":
    st.subheader("Where does profit come from?")
    a,b=st.columns([1.34,1])
    with a:
        st.markdown("**Recorded net sales and profit by market**")
        t=summarize(d,"market").sort_values("Net_sales",ascending=False)
        fig=px.bar(t,x="market",y=["Net_sales","Profit"],barmode="group",
               color_discrete_sequence=[SLATE,TEAL],labels={"market":"Market","value":"Dataset units","variable":"Measure"})
        fig.for_each_trace(lambda tr:tr.update(name=tr.name.replace("_"," ")))
        chart(fig)
    with b:
        st.markdown("**Weighted margin by market**")
        f=px.bar(t,x="market",y="Margin_pct",color="Margin_pct",color_continuous_scale=["#F2A7AD",TEAL],
                 labels={"market":"Market","Margin_pct":"Margin (%)"},text_auto=".1f")
        f.update_coloraxes(showscale=False)
        chart(f)
    t=summarize(d,"segment").sort_values("Profit",ascending=False)
    st.markdown("**Segment mix and contribution**")
    tab(t,["segment","Records","Net_sales","Profit","Margin_pct","Profit_share_pct","Customers"])
    st.caption("Time trend not shown: the supplied CSV has no order date. The comparisons above are cross-sectional.")
    csv_button(t,"Download segment summary","segment_summary.csv")

elif view=="Customers":
    st.subheader("Customer value")
    t=customers(d)
    tiers=t.groupby("Tier",observed=True).agg(Customers=("customer","size"),Net_sales=("Net_sales","sum"),Profit=("Profit","sum")).reset_index()
    tiers["Margin_pct"]=np.where(tiers.Net_sales.gt(0),100*tiers.Profit/tiers.Net_sales,np.nan)
    tab(tiers)
    st.caption("Value tier is based on recorded profit in the current filter. The top tier is the top positive profit decile, including ties; customers are pseudonymized.")
    a,b=st.columns(2)
    with a:
        st.markdown("**Top 10 by profit**")
        profit_bars(t.nlargest(10,"Profit"),"customer",360)
    with b:
        st.markdown("**Bottom 10 by profit**")
        profit_bars(t.nsmallest(10,"Profit"),"customer",360)
    st.markdown("**Customer segment contribution**")
    seg=summarize(d,"segment").sort_values("Profit",ascending=False)
    tab(seg,["segment","Customers","Net_sales","Profit","Margin_pct","Profit_per_customer","Profit_share_pct"])
    csv_button(t,"Download pseudonymous customer breakdown","customer_profitability.csv")

elif view=="Products & categories":
    st.subheader("Products, categories, and low-margin sales")
    t=summarize(d,["product","category"])
    cat=summarize(d,"category").sort_values("Profit",ascending=False)
    pairs=summarize(d,["category","market"])
    focus=cat.head(14).category.tolist()
    pv=pairs[pairs.category.isin(focus)].pivot(index="category",columns="market",values="Margin_pct").reindex(focus)
    st.markdown("**Category × market weighted margin**")
    hm=go.Figure(go.Heatmap(z=pv.to_numpy(),x=pv.columns.tolist(),y=pv.index.tolist(),
         colorscale=[[0,"#C35561"],[.48,"#F3F6F9"],[1,TEAL]],zmid=0,colorbar=dict(title="%"),
         hovertemplate="%{y}<br>%{x}: %{z:.2f}%<extra></extra>"))
    hm.update_yaxes(autorange="reversed")
    chart(hm,420)
    above=t.Net_sales.ge(t.Net_sales.quantile(.75))
    weak=t[above & t.Margin_pct.lt(k["margin"])].sort_values("Net_sales",ascending=False)
    a,b=st.columns([1.15,1])
    with a:
        st.markdown("**High sales, below-view margin**")
        st.caption("Products in the top quartile of net sales with a weighted margin below the current view.")
        if weak.empty:st.write("No products meet both criteria in this view.")
        else:tab(weak.head(15),["product","category","Records","Net_sales","Profit","Margin_pct"])
    with b:
        st.markdown("**Loss-making categories**")
        loss=cat[cat.Profit.lt(0)].sort_values("Profit")
        if loss.empty:st.write("No category has negative total profit in this view.")
        else:tab(loss,["category","Records","Net_sales","Profit","Margin_pct"])
    csv_button(t,"Download product margins","product_margins.csv")

elif view=="Discount lab":
    st.subheader("Discount impact analyzer")
    a,b=st.columns([1.28,1])
    bands=summarize(d,"discount_band").sort_values("discount_band")
    with a:
        st.markdown("**Observed weighted margin by discount band**")
        f=px.bar(bands,x="discount_band",y="Margin_pct",color_discrete_sequence=[TEAL],
          labels={"discount_band":"Recorded discount rate","Margin_pct":"Weighted margin (%)"},text_auto=".1f",
          hover_data={"Records":True,"Net_sales":":,.2f","Profit":":,.2f"})
        f.update_xaxes(categoryorder="array",categoryarray=LABELS)
        chart(f)
    with b:
        st.markdown("**Discounted vs no-discount records**")
        comp=summarize(d,"discounted").rename(columns={"discounted":"Group"})
        tab(comp,["Group","Records","Net_sales","Profit","Margin_pct","Discount_share_pct"])
        st.caption("Band labels are upper-inclusive after 0%. Observed differences may reflect product, customer, and market mix. Discount / gross is a sales reduction, not a causal margin estimate.")
    with st.expander("Check discount bands within categories"):
        local=summarize(d,["category","discount_band"])
        local=local[local.Records.ge(50)].sort_values(["category","discount_band"])
        if local.empty:st.caption("No category-band cell has 50 records in this view.")
        else:tab(local,["category","discount_band","Records","Net_sales","Profit","Margin_pct"])
    st.divider()
    st.markdown("#### What-if: change the line discount by percentage points")
    step=st.slider("Discount change (percentage points)",-15.0,15.0,0.0,.5,key="whatif_slider")
    res=scenario(d,step)
    a,b,c=st.columns(3)
    a.metric("Scenario net sales",money(res["Net_sales"],True),f'{res["Net_sales"]-k["revenue"]:+,.2f}')
    b.metric("Scenario profit",money(res["Profit"],True),f'{res["Profit_change"]:+,.2f}')
    c.metric("Scenario margin",percent(res["Margin_pct"]),f'{res["Margin_pct"]-k["margin"]:+.2f} pp')
    st.caption("Mechanical sensitivity only. Quantities, mix and implied costs stay fixed; line rates are capped at 0–95%. No demand, tax, or shipping-cost response is modeled.")
    csv_button(bands,"Download discount band summary","discount_bands.csv")

elif view=="Markets & regions":
    st.subheader("Geographic profitability")
    geo=st.radio("Group by",["Market","Region","Country"],horizontal=True)
    g={"Market":"market","Region":"region","Country":"country"}[geo]
    t=summarize(d,g).sort_values("Net_sales",ascending=False)
    xs=t.head(15)
    f=px.scatter(xs,x="Net_sales",y="Margin_pct",size="Customers",color_discrete_sequence=[TEAL],hover_name=g,
       hover_data={"Profit":":,.2f","Customers":":,","Records":":,"},labels={"Net_sales":"Recorded net sales","Margin_pct":"Weighted margin (%)"})
    f.add_hline(y=k["margin"],line_dash="dot",annotation_text="Current view margin")
    chart(f)
    t["Watchpoint"]=np.where(t.Profit.lt(0),"Loss-making",np.where((t.Net_sales.ge(t.Net_sales.quantile(.75)))&(t.Margin_pct.lt(k["margin"])),"High sales / below-view margin",""))
    tab(t, [g,"Records","Customers","Net_sales","Profit","Margin_pct","Watchpoint"])
    csv_button(t,"Download geography breakdown","geography_profitability.csv")

else:
    st.subheader("Definitions, checks, and limitations")
    a,b,c=st.columns(3)
    a.metric("Source records",f'{p["counts"]["source_rows"]:,}')
    b.metric("Financial exclusions",f'{checks["financial_exclusions"]:,}')
    c.metric("Zero-profit lines kept",f'{checks["zero_profit_kept"]:,}')
    md=pd.DataFrame([
       ("Gross sales","Sum of Sales (before discounts)"),("Net sales","Sum of Order Item Total (after discounts)"),
       ("Profit","Sum of Order Profit Per Order at item-record grain; cross-checked to Benefit per order"),
       ("Profit margin","Σ profit / Σ net sales. Used for customer, product, category and geography."),
       ("Customer value index","Recorded profit by customer key; the segment table also shows profit per distinct customer."),
       ("Recorded discount intensity","Σ discount amount / Σ gross sales; not a causal margin measure."),
       ("Discount margin gap","Weighted margin of discounted records minus that of no-discount records."),
       ("Scenario profit","Baseline profit minus the incremental discount amount; costs held fixed.")],columns=["Measure","Definition"])
    st.dataframe(md,hide_index=True,width="stretch")
    st.markdown("**Privacy.** This public page uses fabricated transactions, products and customer keys. The source case data is not bundled, retrieved or sent by this application.")
    st.markdown("**Case limits.** The supplied case data has no order dates, distinct order ID, currency code or separate freight cost field. The paper reports descriptive comparisons, not audited company results or causal discount effects.")
