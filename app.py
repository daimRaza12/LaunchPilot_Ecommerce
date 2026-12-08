"""LaunchPilot – interactive dashboard (Streamlit).
Every number is calculated from the CSV files in /data, the same way the AI crew's tools do it."""
import json, math, re
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

TEAL, DARK, CORAL, SOFT = "#0F9D8A", "#0F2B33", "#FF6B4A", "#EEF5F5"

st.set_page_config(page_title="LaunchPilot", page_icon="🚀", layout="wide")

# ───────────────────────── Styling ─────────────────────────
st.markdown(f"""
<style>
  .block-container {{padding-top: 1.5rem; max-width: 1200px;}}
  .hero {{background:{DARK}; color:white; padding:28px 32px; border-radius:18px; margin-bottom:18px;}}
  .hero h1 {{color:white; margin:0; font-size:2.2rem;}}
  .hero p {{color:#BFD8D5; margin:6px 0 0 0; font-size:1.05rem;}}
  .badge-go {{background:{TEAL}; color:white; padding:6px 16px; border-radius:999px; font-weight:700; font-size:1.1rem;}}
  .badge-no {{background:{CORAL}; color:white; padding:6px 16px; border-radius:999px; font-weight:700; font-size:1.1rem;}}
  .card {{background:{SOFT}; border-radius:14px; padding:16px 18px; height:100%;}}
  .card .label {{color:#4B6B70; font-size:0.85rem;}}
  .card .value {{color:{DARK}; font-size:1.7rem; font-weight:700; line-height:1.2;}}
  .card .sub {{color:{TEAL}; font-size:0.82rem;}}
  .step {{background:{SOFT}; border-left:5px solid {TEAL}; border-radius:10px; padding:12px 16px; margin-bottom:10px;}}
  .agent {{background:white; border:2px solid {SOFT}; border-radius:14px; padding:14px; text-align:center; height:100%;}}
  .agent b {{color:{DARK};}}
  h2, h3 {{color:{DARK};}}
</style>""", unsafe_allow_html=True)

def card(label, value, sub=""):
    return f'<div class="card"><div class="label">{label}</div><div class="value">{value}</div><div class="sub">{sub}</div></div>'

# ───────────────────────── Data (built in, no files needed) ─────────────────────────
comp = pd.DataFrame([
    ['HydroPeak', 'HydroPeak 32oz Classic', 34.95, 4.7, 48210, 9800, 'double-wall|wide mouth|lifetime warranty|powder coat'],
    ['FrostFlask', 'FrostFlask Ultra 32oz', 24.99, 4.5, 21544, 7400, 'double-wall|straw lid|dishwasher safe'],
    ['IronLeaf', 'IronLeaf Sport 32oz', 21.99, 4.4, 15020, 5200, 'double-wall|3 lids|budget'],
    ['TempIQ', 'TempIQ Smart Bottle 25oz', 39.99, 4.1, 3890, 1900, 'LED temperature lid|double-wall|USB charging'],
    ['GlowSip', 'GlowSip LED Temp Bottle 17oz', 19.99, 3.8, 6120, 2600, 'LED temperature lid|single battery|double-wall'],
    ['Owlet Gear', 'Owlet Gear Free Sip 32oz', 29.99, 4.8, 39870, 8900, 'double-wall|leak-proof|straw+chug lid|cup-holder fit'],
    ['SummitCo', 'SummitCo Trek 32oz', 17.99, 4.2, 8730, 3100, 'double-wall|budget|carry loop'],
    ['Nimbus', 'Nimbus Smart Hydration 32oz', 44.99, 4.0, 2210, 950, 'LED temperature lid|hydration reminder app|bluetooth']
], columns=['competitor', 'product', 'price_usd', 'rating', 'review_count', 'est_monthly_units', 'features'])

rev = pd.DataFrame([
    ['TempIQ', 5, 'Love seeing the temperature on the lid, my coffee stays hot all morning.'],
    ['TempIQ', 2, 'The LED lid battery died after three weeks and the charging port is flimsy.'],
    ['TempIQ', 1, 'Lid leaks when I put it in my bag. Ruined my laptop sleeve.'],
    ['TempIQ', 4, 'Great insulation and smart display, but too tall for my car cup holder.'],
    ['TempIQ', 2, 'Expensive for 25oz, too small for the gym and the battery dies fast.'],
    ['TempIQ', 5, 'Accurate temperature reading, perfect for my baby formula water.'],
    ['GlowSip', 1, 'Battery is not replaceable, display stopped working after a month. Waste of money.'],
    ['GlowSip', 2, 'Leaks around the lid and the paint chips easily.'],
    ['GlowSip', 4, 'Cheap and the temperature display is fun, but it is small.'],
    ['GlowSip', 1, 'Dented the first time I dropped it. Water only stays cold a few hours.'],
    ['GlowSip', 3, 'Okay value, the temperature reading is sometimes wrong.'],
    ['Nimbus', 2, 'Too expensive and the app keeps disconnecting. Battery dies every week.'],
    ['Nimbus', 4, 'Reminders help me drink more water, and the display is accurate.'],
    ['Nimbus', 1, 'Bluetooth never pairs, returned it. Hand wash only is annoying.'],
    ['HydroPeak', 5, 'Ice still there after 24 hours, built like a tank. Worth the money.'],
    ['HydroPeak', 4, 'Keeps water cold all day but does not fit my car cup holder.'],
    ['HydroPeak', 2, 'Dented easily and the powder coat chipped. Too expensive for what it is.'],
    ['HydroPeak', 5, 'Lifetime warranty actually honored, love this brand.'],
    ['HydroPeak', 3, 'Hard to clean the lid, mold in the gasket after a month.'],
    ['FrostFlask', 4, 'Great value, cold for 24 hours, dishwasher safe is a big plus.'],
    ['FrostFlask', 2, 'Straw lid leaks in my backpack every time.'],
    ['FrostFlask', 5, 'Perfect size for the gym and keeps ice all day.'],
    ['FrostFlask', 3, 'Smells metallic at first and the straw is hard to clean.'],
    ['IronLeaf', 4, 'Three lids for the price is a great deal.'],
    ['IronLeaf', 2, 'Paint chips and it dented quickly. Cheap feel.'],
    ['IronLeaf', 1, 'Leaks from the spout lid, terrible seal.'],
    ['Owlet Gear', 5, 'Totally leak proof, fits my car cup holder, keeps cold all day.'],
    ['Owlet Gear', 5, 'Best bottle I have owned, easy to clean and no leaks.'],
    ['Owlet Gear', 4, 'Love it, wish it showed the temperature like the smart bottles.'],
    ['Owlet Gear', 3, 'Good bottle but a bit pricey and the straw is hard to clean.'],
    ['SummitCo', 3, 'Cheap and decent, but only keeps cold for about 10 hours.'],
    ['SummitCo', 2, 'Dented and the lid cracked after two weeks.'],
    ['SummitCo', 4, 'Great budget pick for kids, light and simple.']
], columns=['competitor', 'rating', 'review_text'])

kw = pd.DataFrame([
    ['insulated water bottle', 165000, 0.92, 1.45, 6],
    ['32 oz water bottle', 110000, 0.88, 1.3, 9],
    ['smart water bottle', 40500, 0.55, 1.1, 38],
    ['water bottle with temperature display', 18100, 0.31, 0.85, 64],
    ['led temperature water bottle', 9900, 0.27, 0.8, 71],
    ['leak proof water bottle', 49500, 0.74, 1.2, 14],
    ['water bottle that fits in cup holder', 14800, 0.42, 0.95, 22],
    ['stainless steel water bottle', 90500, 0.9, 1.35, 3],
    ['vacuum insulated bottle 32oz', 12100, 0.61, 1.05, 11],
    ['dishwasher safe water bottle', 8100, 0.38, 0.9, 17],
    ['gym water bottle', 33100, 0.7, 1.15, 12],
    ['hot and cold water bottle', 22200, 0.58, 0.95, 19]
], columns=['keyword', 'monthly_search_volume', 'competition', 'cpc_usd', 'trend_12m_pct'])

sales = pd.DataFrame([
    ['2025-01', 410],
    ['2025-02', 430],
    ['2025-03', 520],
    ['2025-04', 640],
    ['2025-05', 820],
    ['2025-06', 1010],
    ['2025-07', 1120],
    ['2025-08', 1060],
    ['2025-09', 780],
    ['2025-10', 600],
    ['2025-11', 700],
    ['2025-12', 880],
    ['2026-01', 480],
    ['2026-02', 500],
    ['2026-03', 610],
    ['2026-04', 760],
    ['2026-05', 960],
    ['2026-06', 1180],
    ['2026-07', 1310],
    ['2026-08', 1240],
    ['2026-09', 900],
    ['2026-10', 700],
    ['2026-11', 820],
    ['2026-12', 1010]
], columns=['month', 'units_sold'])

SMART = ["TempIQ", "GlowSip", "Nimbus"]

# ───────────────────────── Sidebar inputs ─────────────────────────
with st.sidebar:
    st.markdown("## 🚀 LaunchPilot")
    st.caption("Change any number below. The whole dashboard updates.")
    st.markdown("**Prices & costs**")
    price = st.slider("Regular price ($)", 20.0, 50.0, 34.99, 0.5)
    launch_price = st.slider("Launch price ($)", 20.0, 50.0, 31.99, 0.5)
    unit_cost = st.number_input("Factory cost per unit ($)", 1.0, 40.0, 9.80, 0.1)
    freight = st.number_input("Freight + duty per unit ($)", 0.0, 10.0, 1.20, 0.1)
    fba = st.number_input("Fulfilment fee per unit ($)", 0.0, 15.0, 5.40, 0.1)
    referral = st.slider("Marketplace fee (%)", 5, 25, 15) / 100
    returns = st.slider("Return rate (%)", 0, 15, 4) / 100
    tacos = st.slider("Ad spend (% of revenue)", 0, 30, 12) / 100
    st.markdown("**Supply & budget**")
    lead = st.slider("Supplier lead time (days)", 15, 120, 45, 5)
    moq = st.number_input("Minimum order (units)", 100, 5000, 500, 50)
    order_cost = st.number_input("Cost per purchase order ($)", 50, 2000, 350, 50)
    hold = st.slider("Holding cost per year (%)", 5, 50, 25) / 100
    budget = st.number_input("Launch budget ($)", 5000, 200000, 35000, 1000)
    service = st.select_slider("In-stock target", [0.80, 0.85, 0.90, 0.95, 0.98, 0.99], 0.95)
    mult = st.slider("Demand vs. our 20oz bottle", 0.5, 1.5, 0.9, 0.05)

# ───────────────────────── Calculations (same logic as the crew's tools) ─────────────────────────
landed = unit_cost + freight
def economics(p):
    pre_ad = p - landed - fba - p*referral - p*returns
    profit = pre_ad - p*tacos
    return dict(price=p, profit=profit, margin=profit/p*100, breakeven_acos=pre_ad/p*100)
reg, lau = economics(price), economics(launch_price)

def forecast(months=6):
    y = sales.units_sold.values.astype(float); t = np.arange(len(y))
    moy = pd.PeriodIndex(sales.month, freq="M").month.values
    slope, icpt = np.polyfit(t, y, 1)
    ratio = y/(icpt+slope*t); seas = {m: ratio[moy == m].mean() for m in range(1, 13)}
    start, last = pd.Period("2027-03", "M"), pd.Period(sales.month.iloc[-1], "M")
    rows = []
    for i in range(months):
        per = start+i; steps = (per-last).n+len(y)-1
        ramp = min(1.0, 0.55+0.15*i)
        rows.append((str(per), int(round((icpt+slope*steps)*seas[per.month]*mult*ramp))))
    resid = y-(icpt+slope*t)*np.array([seas[m] for m in moy])
    return pd.DataFrame(rows, columns=["month", "units"]), float(resid.std()*mult), (y[12:].sum()/y[:12].sum()-1)*100
fc, dstd, yoy = forecast()
avg = fc.units.mean()
h = landed*hold
eoq = math.sqrt(2*avg*12*order_cost/h)
lt = lead/30
z = NormalDist().inv_cdf(service)
safety = z*dstd*math.sqrt(lt)
rop = avg*lt+safety
raw_po = max(moq, avg*2+safety)
first_po = int(math.ceil(raw_po/50)*50)
cash = raw_po*landed
left = budget-cash

kw2 = kw.copy()
smart_kw = kw2[kw2.keyword.str.contains("smart|temperature|led", case=False)]
smart_vol = int(smart_kw.monthly_search_volume.sum())
smart_growth = float(smart_kw.trend_12m_pct.mean())
smart_comp = float(smart_kw.competition.mean())

checks = {
    "Demand is growing fast (smart-bottle searches up 20%+)": smart_growth >= 20,
    "Competition in the smart segment is low (under 0.5)": smart_comp < 0.5,
    "Regular price keeps net margin at 15% or more": reg["margin"] >= 15,
    "Launch price keeps net margin at 15% or more": lau["margin"] >= 15,
    "First order fits inside the budget": cash <= budget,
}
go_decision = all(checks.values())

# ───────────────────────── Hero ─────────────────────────
badge = '<span class="badge-go">GO</span>' if go_decision else '<span class="badge-no">NO-GO</span>'
st.markdown(f"""<div class="hero"><div style="float:right">{badge}</div>
<h1>🚀 LaunchPilot</h1>
<p>AI launch team for online sellers · Example product: <b>AquaNest ThermoSmart 32oz</b> · Launch: March 2027</p></div>""",
            unsafe_allow_html=True)

c = st.columns(5)
kpis = [("Smart-bottle searches", f"{smart_vol/1000:.1f}K / mo", f"+{smart_growth:.1f}% per year"),
        ("Regular price", f"${price:.2f}", f"{reg['margin']:.1f}% net margin"),
        ("Launch price", f"${launch_price:.2f}", f"{lau['margin']:.1f}% net margin"),
        ("First order", f"{first_po:,} units", f"${cash:,.0f} cash"),
        ("Budget left for ads", f"${left:,.0f}", f"of ${budget:,.0f}")]
for col, k in zip(c, kpis):
    col.markdown(card(*k), unsafe_allow_html=True)
st.write("")

tabs = st.tabs(["🏁 Decision", "📈 Market", "🗣️ Customers", "💲 Pricing", "📦 Inventory", "✍️ Listing", "🧠 How it works"])

# ───────────────────────── Decision ─────────────────────────
with tabs[0]:
    st.subheader("Should we launch? " + ("**Yes, GO.**" if go_decision else "**Not yet, NO-GO.**"))
    st.caption("The decision is a simple 5-point checklist, calculated from the numbers in the sidebar.")
    for text, ok in checks.items():
        st.markdown(f'<div class="step">{"✅" if ok else "❌"}&nbsp; {text}</div>', unsafe_allow_html=True)
    st.info("💡 Try it: drag **Regular price** down to $27 in the sidebar and watch the margin check fail.")

# ───────────────────────── Market ─────────────────────────
with tabs[1]:
    st.subheader("Is there demand?")
    a, b = st.columns(2)
    with a:
        k = kw2.assign(segment=np.where(kw2.keyword.str.contains("smart|temperature|led", case=False), "Smart bottle", "Regular bottle"))
        fig = px.scatter(k, x="competition", y="trend_12m_pct", size="monthly_search_volume", color="segment",
                         hover_name="keyword", color_discrete_map={"Smart bottle": CORAL, "Regular bottle": TEAL},
                         labels={"competition": "Competition (0 = easy, 1 = hard)", "trend_12m_pct": "Growth in 12 months (%)"},
                         size_max=45)
        fig.update_layout(title="Best keywords: high growth + low competition (top left)", height=380, margin=dict(t=50, b=10))
        st.plotly_chart(fig, width="stretch")
    with b:
        fig = px.bar(kw2.sort_values("monthly_search_volume"), x="monthly_search_volume", y="keyword", orientation="h",
                     color_discrete_sequence=[TEAL], labels={"monthly_search_volume": "Searches per month", "keyword": ""})
        fig.update_layout(title="Monthly searches", height=380, margin=dict(t=50, b=10))
        st.plotly_chart(fig, width="stretch")
    st.success(f"Smart bottles: **{smart_vol:,} searches a month**, growing **{smart_growth:.1f}%** a year, competition only **{smart_comp:.2f}**.")

# ───────────────────────── Customers ─────────────────────────
THEMES = {"Leaks / lid seal": ["leak", "seal", "spout"], "Battery / electronics": ["battery", "charging", "display stopped", "bluetooth", "app", "pairs", "port"],
          "Insulation": ["cold", "hot", "ice", "hours", "insulation"], "Dents / paint": ["dent", "chip", "paint", "coat", "cracked"],
          "Cup-holder / size": ["cup holder", "too tall", "small", "size", "25oz", "17oz"], "Cleaning": ["clean", "mold", "dishwasher", "hand wash", "smell", "gasket"],
          "Price / value": ["expensive", "pricey", "price", "value", "money", "deal", "cheap"]}
with tabs[2]:
    st.subheader("What do customers complain about?")
    rows = []
    for seg, mask in [("Smart bottles", rev.competitor.isin(SMART)), ("Regular bottles", ~rev.competitor.isin(SMART))]:
        d = rev[mask]
        for th, ws in THEMES.items():
            hits = d[d.review_text.str.lower().apply(lambda t: any(w in t for w in ws))]
            rows.append((seg, th, int((hits.rating <= 3).sum())))
    th_df = pd.DataFrame(rows, columns=["segment", "theme", "complaints"])
    fig = px.bar(th_df, x="complaints", y="theme", color="segment", barmode="group", orientation="h",
                 color_discrete_map={"Smart bottles": CORAL, "Regular bottles": TEAL}, labels={"complaints": "Number of complaints", "theme": ""})
    fig.update_layout(height=420, margin=dict(t=10))
    st.plotly_chart(fig, width="stretch")
    avg_star = rev.groupby("competitor").rating.mean().round(2).reset_index().sort_values("rating")
    a, b = st.columns([1, 1])
    with a:
        fig = px.bar(avg_star, x="rating", y="competitor", orientation="h", color_discrete_sequence=[TEAL],
                     labels={"rating": "Average stars", "competitor": ""}, range_x=[0, 5])
        fig.update_layout(title="Average stars per competitor", height=340, margin=dict(t=50))
        st.plotly_chart(fig, width="stretch")
    with b:
        st.markdown("#### What this means for us")
        st.markdown("- **Battery** is the #1 complaint on smart bottles. Our 60-day USB-C battery is the answer.\n"
                    "- **Leaks** hurt every brand. Our silicone double seal is a selling point.\n"
                    "- **Cup-holder fit** is a gap. Our tapered base fixes it.\n"
                    "- **Biggest risk:** if the battery fails, our whole story fails.")
    with st.expander("Read the raw reviews"):
        st.dataframe(rev, width="stretch", hide_index=True)

# ───────────────────────── Pricing ─────────────────────────
with tabs[3]:
    st.subheader("Where does each dollar go?")
    a, b = st.columns([1.2, 1])
    with a:
        parts = {"Factory + freight": landed, "Fulfilment": fba, "Marketplace fee": price*referral,
                 "Returns": price*returns, "Ads": price*tacos, "Profit": max(reg["profit"], 0)}
        fig = go.Figure(go.Bar(x=list(parts.keys()), y=list(parts.values()),
                               marker_color=[DARK, "#4B6B70", "#7FA5A8", "#B7D1D3", CORAL, TEAL],
                               text=[f"${v:.2f}" for v in parts.values()], textposition="outside"))
        fig.update_layout(title=f"One bottle sold at ${price:.2f}", height=380, yaxis_title="$ per bottle", margin=dict(t=50))
        st.plotly_chart(fig, width="stretch")
    with b:
        st.markdown(card("Profit per bottle", f"${reg['profit']:.2f}", f"{reg['margin']:.1f}% margin"), unsafe_allow_html=True)
        st.write("")
        st.markdown(card("Break-even ad cost", f"{reg['breakeven_acos']:.1f}%", "of price. Spend above this = loss"), unsafe_allow_html=True)
        st.write("")
        st.markdown(card("Profit at 1,000 sales / month", f"${reg['profit']*1000:,.0f}", "regular price"), unsafe_allow_html=True)
    prices = np.arange(24, 46, 1.0)
    m = [economics(p)["margin"] for p in prices]
    fig = go.Figure(go.Scatter(x=prices, y=m, mode="lines+markers", line=dict(color=TEAL, width=3)))
    fig.add_hline(y=15, line_dash="dash", line_color=CORAL, annotation_text="15% minimum margin")
    fig.update_layout(title="Net margin at different prices", xaxis_title="Price ($)", yaxis_title="Net margin (%)", height=320, margin=dict(t=50))
    st.plotly_chart(fig, width="stretch")
    cp = comp.sort_values("price_usd")
    fig = px.bar(cp, x="competitor", y="price_usd", color_discrete_sequence=["#B7D1D3"], labels={"price_usd": "Price ($)", "competitor": ""})
    fig.add_hline(y=price, line_color=CORAL, annotation_text=f"Our price ${price:.2f}")
    fig.update_layout(title="Our price vs. competitors", height=320, margin=dict(t=50))
    st.plotly_chart(fig, width="stretch")

# ───────────────────────── Inventory ─────────────────────────
with tabs[4]:
    st.subheader("How many bottles should we order?")
    fig = go.Figure(go.Bar(x=fc.month, y=fc.units, marker_color=TEAL, text=fc.units, textposition="outside"))
    fig.update_layout(title="6-month demand forecast (units)", height=340, margin=dict(t=50), yaxis_title="Units")
    st.plotly_chart(fig, width="stretch")
    c = st.columns(4)
    for col, kk in zip(c, [("First order", f"{first_po:,}", "units"), ("Safety stock", f"{round(safety):,}", "extra units as a buffer"),
                           ("Reorder point", f"{round(rop):,}", "order again at this stock level"), ("Cash needed", f"${cash:,.0f}", f"${left:,.0f} left for ads")]):
        col.markdown(card(*kk), unsafe_allow_html=True)
    st.write("")
    po_date = pd.Period("2027-03", "M") - math.ceil(lt) - 1
    st.info(f"📅 Place the first order by **{po_date}** so it arrives before the March launch (supplier takes {lead} days).")
    if cash > budget:
        st.error("The first order costs more than the budget. Lower the order or raise the budget.")

# ───────────────────────── Listing ─────────────────────────
def audit(title, bullets):
    text = " ".join([title]+bullets).lower(); issues, score = [], 100
    if len(title) > 200: issues.append(f"Title is {len(title)} characters (limit 200)"); score -= 15
    if len(title) < 80: issues.append("Title is short. Add keywords"); score -= 5
    if len(bullets) != 5: issues.append(f"{len(bullets)} bullets (use exactly 5)"); score -= 10
    banned = [w for w in ["best", "#1", "guaranteed", "cure", "free shipping", "cheapest", "100% safe"] if w in text]
    if banned: issues.append(f"Risky claims: {banned}"); score -= 8*len(banned)
    flat = text.replace(" ", "").replace("-", "")
    miss = [k for k in ["insulated water bottle", "32 oz", "temperature", "leak proof", "cup holder", "smart water bottle"] if k.replace(" ", "") not in flat]
    if miss: issues.append(f"Missing keywords: {miss}"); score -= 4*len(miss)
    pains = {"leaks": ["leak"], "battery": ["battery", "usb-c", "rechargeable"], "cup holder": ["cup holder"], "durability": ["dent", "warranty"], "cleaning": ["dishwasher", "clean"]}
    un = [p for p, ws in pains.items() if not any(w in text for w in ws)]
    if un: issues.append(f"Customer pain points not covered: {un}"); score -= 5*len(un)
    return max(score, 0), issues

with tabs[5]:
    st.subheader("Listing quality checker")
    st.caption("Edit the text and press the button. The checker scores it from 0 to 100, like the copywriter agent's tool.")
    title = st.text_area("Product title", "AquaNest ThermoSmart 32 oz Insulated Water Bottle with LED Temperature Display, Leak Proof Stainless Steel Smart Water Bottle, Fits Cup Holder, USB-C Battery, BPA-Free", height=90)
    defaults = ["LED Temperature Display: see your water temperature at a glance on the smart lid.",
                "Leak Proof and Insulated: silicone double seal, triple-wall vacuum keeps drinks cold 36h or hot 18h.",
                "Built to Last: 18/8 stainless steel body with a lifetime dent warranty.",
                "Rechargeable USB-C Battery: lasts up to 60 days per charge.",
                "Cup Holder Fit and Easy Cleaning: tapered base, wide mouth and dishwasher-safe lid."]
    bullets = [st.text_input(f"Bullet {i+1}", d) for i, d in enumerate(defaults)]
    if st.button("Check my listing", type="primary"):
        s, iss = audit(title, bullets)
        (st.success if s >= 85 else st.warning)(f"Score: {s} / 100")
        for i in iss: st.write("•", i)
        if not iss: st.write("No issues. The listing is launch-ready.")

# ───────────────────────── How it works ─────────────────────────
with tabs[6]:
    st.subheader("How LaunchPilot works")
    st.markdown(f'<div class="step"><b>1. You give</b> a product brief and your own sales, review, keyword and competitor data.</div>'
                f'<div class="step"><b>2. The manager AI</b> splits the job and hands it to five specialists.</div>'
                f'<div class="step"><b>3. Each specialist</b> uses code tools to calculate real numbers, not guesses.</div>'
                f'<div class="step"><b>4. The manager</b> checks the work and writes one Go / No-Go plan.</div>', unsafe_allow_html=True)
    st.write("")
    ag = [("📈", "Market Analyst", "Demand, growth, timing"), ("🗣️", "Customer Voice", "Reviews and pain points"), ("💲", "Pricing Strategist", "Price and margin"),
          ("📦", "Inventory Planner", "Forecast and order size"), ("✍️", "SEO Copywriter", "Listing text")]
    cols = st.columns(5)
    for col, (ic, n, d) in zip(cols, ag):
        col.markdown(f'<div class="agent"><div style="font-size:2rem">{ic}</div><b>{n}</b><br><span style="color:#4B6B70;font-size:0.85rem">{d}</span></div>', unsafe_allow_html=True)
    st.caption("Built with CrewAI (hierarchical process) · Groq LLM · Serper web search · Python and pandas. This dashboard shows the same calculations the agents' tools run.")
    plan = Path(__file__).parent/"launch_plan.md"
    if plan.exists():
        with st.expander("Full report written by the AI crew"):
            st.markdown(plan.read_text(encoding="utf-8"))

st.markdown("---")
st.caption("LaunchPilot · Multi-Agent AI for e-commerce launches · Demo data for AquaNest")
