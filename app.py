"""EU ETS Carbon Desk: classroom-only EUA futures and abatement decision simulator.

Run: streamlit run app.py
All prices and emissions initially shown are HYPOTHETICAL inputs, not market feeds.
"""
import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from eua import (
    CONTRACT_SIZE, abatement_case, contracts_to_buy, futures_price,
    hedge_cash_flows, marginal_abatement_cost, optimal_abatement,
)

st.set_page_config(page_title="EU Carbon Desk | EUA Futures", page_icon="🌱", layout="wide")

st.markdown("""
<style>
.block-container { max-width: 1330px; padding-top: 2rem; padding-bottom: 3rem; }
.hero { padding: 1.35rem 1.6rem 1.25rem; border: 1px solid #255369;
    border-radius: 16px; background: linear-gradient(110deg,#103642 0%,#0e243a 70%,#14263e 100%);
    margin-bottom: 1.1rem; }
.eyebrow { color: #6ae3cb; letter-spacing: .16em; text-transform: uppercase; font-size: .78rem; font-weight: 750; }
.hero h1 { color:#f6fbff; margin: .35rem 0 .4rem; font-size: 2.45rem; font-weight: 770; }
.hero p { color:#c0d3e1; margin:0; font-size: 1rem; max-width: 850px; }
.smallcap { letter-spacing:.09em; text-transform:uppercase; color:#70cdbf; font-size:.78rem; font-weight:700; }
[data-testid="stMetric"] { background-color: #112638; border: 1px solid #294558; border-radius: 12px; padding: 1rem 1.1rem; }
[data-testid="stMetricLabel"] { font-size:.84rem; }
[data-testid="stMetricValue"] { font-size:1.72rem; }
[data-testid="stSidebar"] { border-right:1px solid #294253; }
footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


def eur(value: float, digits: int = 0) -> str:
    """Readable EUR amount (avoid dollar signs, which Markdown treats as math)."""
    return f"€{value:,.{digits}f}"


def tonnes(value: float, digits: int = 0) -> str:
    return f"{value:,.{digits}f} t"


def themed_chart(chart: alt.Chart, height: int = 320) -> None:
    st.altair_chart(
        chart.properties(height=height).configure_axis(
            labelColor="#b9cbdb", titleColor="#b9cbdb", gridColor="#2b4054",
            domainColor="#40566a", tickColor="#40566a", labelFontSize=12,
            titleFontSize=12,
        ).configure_legend(labelColor="#b9cbdb", titleColor="#b9cbdb"),
        width="stretch",
    )


st.markdown("""
<div class="hero">
  <div class="eyebrow">EU ETS · Risk management lab</div>
  <h1>CARBON <span style="color:#69e0cc">DESK</span></h1>
  <p>Should an EU-regulated company buy EUA futures, reduce its emissions, or do both?
  Explore carbon pricing, contract sizing and the cost of cutting versus buying allowances.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### ⚙️ Scenario controls")
    st.caption("**DEMO MODE** · User-editable hypothetical assumptions · Not live ICE quotes")
    with st.expander("01 · Carbon market", expanded=True):
        spot = st.number_input("EUA spot now (€/tCO₂e)", min_value=0.01, value=75.00, step=1.0)
        annual_rate_pct = st.number_input("Funding rate (% per year)", value=3.00, step=0.25,
                                           min_value=-5.0, max_value=25.0)
        carry_pct = st.number_input("Non-financing carry benefit (%/year)", value=0.0,
                                    min_value=0.0, max_value=20.0, step=0.25,
                                    help="Optional convenience/banking benefit in the teaching model; normally set to zero for EUAs.")
        maturity_months = st.slider("Time until expiry (months)", min_value=1, max_value=24, value=12)
        quote_source = st.radio("Futures entry price", ["Model-implied", "Custom scenario quote"],
                                horizontal=False, help="Manual mode is a hypothetical quotation, not a market feed.")
        market_entry = None
        if quote_source == "Custom scenario quote":
            market_entry = st.number_input("Assumed entry futures (€/tCO₂e)", min_value=0.01,
                                            value=79.0, step=0.5)

    with st.expander("02 · Corporate carbon exposure", expanded=True):
        gross_emissions = st.number_input("Emissions before cuts (tCO₂e)", min_value=1_000,
                                          max_value=10_000_000, value=80_000, step=1_000)
        max_cut_pct = st.slider("Maximum feasible abatement (%)", 0, 90, 40)
        if max_cut_pct:
            planned_cut_pct = st.slider("Planned abatement (%)", 0, max_cut_pct, min(20, max_cut_pct),
                                        help="Reductions assumed committed *before* futures are sized.")
        else:
            planned_cut_pct = 0
            st.caption("No feasible abatement; planned cuts are 0%.")
        hedge_pct = st.slider("Hedge planned EUA need (%)", 0, 100, 75, step=5)
        rounding = st.selectbox("Whole-contract rounding", ["floor", "nearest", "ceil"],
                                help="Floor avoids hedging more than the target. Other choices can overshoot it.")

    with st.expander("03 · Cost of cutting", expanded=False):
        mac_start = st.number_input("First tonne's marginal cost (€/t)", 0.0, 1_000.0, 25.0, step=5.0)
        mac_end = st.number_input("Last feasible tonne's marginal cost (€/t)",
                                   min_value=mac_start, max_value=2_000.0,
                                   value=max(120.0, mac_start), step=5.0)
    with st.expander("04 · Compliance price scenarios", expanded=False):
        downside = st.number_input("Lower future EUA spot (€/t)", min_value=0.0,
                                    value=50.0, step=5.0)
        expected = st.number_input("Base future EUA spot (€/t)", min_value=0.0,
                                    value=90.0, step=5.0)
        upside = st.number_input("Higher future EUA spot (€/t)", min_value=0.0,
                                  value=130.0, step=5.0)
    st.caption("ICE EUA Futures: **1 lot = 1,000 EUAs** · EUR per tonne · physically delivered.")
    st.link_button("ICE contract specification ↗", "https://www.ice.com/products/197/EUA-Futures/specs")

rate = annual_rate_pct / 100
benefit = carry_pct / 100
years = maturity_months / 12
model_futures = futures_price(spot, rate, benefit, years)
entry_futures = market_entry if market_entry is not None else model_futures
capacity = gross_emissions * max_cut_pct / 100
planned_cut = gross_emissions * planned_cut_pct / 100
planned_remaining = gross_emissions - planned_cut
contracts = contracts_to_buy(planned_remaining, hedge_pct / 100, CONTRACT_SIZE, rounding)
covered = contracts * CONTRACT_SIZE
actual_hedge_pct = 100 * covered / planned_remaining if planned_remaining else 0
base_hedge = hedge_cash_flows(planned_remaining, expected, entry_futures, contracts)
planned_cost = abatement_case(gross_emissions, planned_cut, expected, capacity, mac_start, mac_end)
ideal_cut = optimal_abatement(expected, gross_emissions, capacity, mac_start, mac_end)
ideal_case = abatement_case(gross_emissions, ideal_cut, expected, capacity, mac_start, mac_end)
buy_case = abatement_case(gross_emissions, 0, expected, capacity, mac_start, mac_end)

st.caption("MODEL ASSUMPTIONS  /  No live feed · EUR amounts · 1 EUA covers 1 tCO₂e · Company is a future allowance **buyer**, so its hedge is **long** futures")
mc1, mc2, mc3, mc4 = st.columns(4)
mc1.metric("Model futures · €/t", eur(model_futures, 2))
mc2.metric("Hedge lots · long", f"{contracts:,}", help="One full-sized ICE EUA futures contract covers 1,000 tonnes.")
mc3.metric("Planned allowance need", tonnes(planned_remaining))
mc4.metric("Base net carbon outlay", eur(planned_cost["abatement_cost_eur"] + base_hedge["hedged_eur"]),
           help="Planned emissions reduction expense + allowance purchase expense − futures gain (or + loss).")

if not downside <= expected <= upside:
    st.warning("**Scenario order:** the lower, base and higher future EUA spot prices are not in ascending order, so the scenario names may not match the prices. Check section 04 in the sidebar.")
if covered > planned_remaining:
    st.warning(f"**Overhedge:** {tonnes(covered)} in futures exceeds {tonnes(planned_remaining)} in planned EUA needs. Try floor rounding or a smaller hedge ratio.")

pricing_tab, hedge_tab, abatement_tab, scenario_tab = st.tabs([
    "01  Futures pricing", "02  Hedge sizing", "03  Cut vs. buy", "04  Scenario lab",
])

with pricing_tab:
    st.markdown("### How much should an EUA futures contract cost?")
    st.write("A company expecting to buy EU allowances later can estimate a futures entry price with a simple **financing (cost-of-carry)** relationship. The observed futures quote may differ from this model estimate.")
    a, b = st.columns([1.6, 1])
    with a:
        maturities = np.linspace(0, 2, 49)
        curve = pd.DataFrame({
            "Months until delivery": maturities * 12,
            "Theoretical €/t": [futures_price(spot, rate, benefit, t) for t in maturities],
        })
        curve_line = alt.Chart(curve).mark_line(color="#62dfc9", strokeWidth=3).encode(
            x=alt.X("Months until delivery:Q", title="Time to delivery (months)", scale=alt.Scale(domain=[0, 24])),
            y=alt.Y("Theoretical €/t:Q", title="Theoretical EUA futures (€/t)",
                    scale=alt.Scale(zero=False)),
            tooltip=[alt.Tooltip("Months until delivery:Q", format=".0f"),
                     alt.Tooltip("Theoretical €/t:Q", format=".2f")],
        )
        marked = pd.DataFrame({"Months until delivery": [maturity_months],
                               "Entry futures €/t": [entry_futures]})
        mark = alt.Chart(marked).mark_point(color="#f4ca87", filled=True, size=180).encode(
            x="Months until delivery:Q", y="Entry futures €/t:Q",
            tooltip=["Months until delivery:Q", alt.Tooltip("Entry futures €/t:Q", format=".2f")],
        )
        themed_chart(curve_line + mark, 320)
        st.caption("Teal line = model-implied forward curve. Gold dot = chosen hedge entry. Illustration assumes constant annual carry rates across maturities.")
    with b:
        st.markdown("#### Transparent formula")
        st.latex(r"F_{0,T}=S_0 e^{(r-y)T}")
        st.markdown(
            f"**S₀ = {eur(spot, 2)}/t** · EUA spot assumption  \n"
            f"**r = {annual_rate_pct:.2f}%/yr** · annual funding rate  \n"
            f"**y = {carry_pct:.2f}%/yr** · optional annual carry benefit  \n"
            f"**T = {years:.2f} yr** · time to expiry"
        )
        st.metric("Theoretical futures", f"{eur(model_futures, 2)}/t")
        if market_entry is not None:
            st.metric("Custom entry − theoretical", f"{eur(entry_futures - model_futures, 2)}/t")
        st.info("If r > y, the model curve slopes upward (contango). This is a cost-of-carry estimate, **not** a forecast of the future spot price.")
    with st.expander("Why can actual EUA futures prices differ?"):
        st.write("Real quotes reflect funding, funding spreads, liquidity, bid–ask spreads, regulatory expectations, supply/demand and any benefits of holding allowances. The model does not create a real-time market quote. EUAs can be banked, but the simplified rate inputs should not be treated as measured market carry.")

with hedge_tab:
    st.markdown("### Protect the cost of allowances you need to buy later")
    st.write("A company with future emissions is economically **short allowances**: a price rise increases its compliance bill. Buying futures (**long futures**) produces gains when futures prices increase, offsetting some of that higher bill.")
    k1, k2, k3 = st.columns(3)
    k1.metric("Planned exposure", tonnes(planned_remaining))
    k2.metric("Whole ICE contracts", f"{contracts:,} long")
    k3.metric("Effective coverage", f"{actual_hedge_pct:.1f}%")
    st.latex(r"N = \operatorname{round}\!\left(\frac{Q_{\mathrm{allowances}}\times h}{1{,}000}\right)")
    st.caption(f"{tonnes(planned_remaining)} × {hedge_pct}% ÷ {CONTRACT_SIZE:,} = {planned_remaining * hedge_pct / 100 / CONTRACT_SIZE:,.2f} target lots; **{rounding}** rounding → {contracts:,} contracts. Real futures must be traded in whole lots.")

    lo = max(0.0, min(downside, expected, upside, entry_futures) * .65)
    hi = max(downside, expected, upside, entry_futures) * 1.35 + 1
    levels = np.linspace(lo, hi, 81)
    cost_rows = []
    for p in levels:
        cf = hedge_cash_flows(planned_remaining, float(p), entry_futures, contracts)
        cost_rows.append({"EUA spot at expiry (€/t)": p, "Strategy": "Unhedged", "Net purchase cost (€)": cf["unhedged_eur"]})
        cost_rows.append({"EUA spot at expiry (€/t)": p, "Strategy": "Long futures hedge", "Net purchase cost (€)": cf["hedged_eur"]})
    cost_df = pd.DataFrame(cost_rows)
    cost_chart = alt.Chart(cost_df).mark_line(strokeWidth=3).encode(
        x=alt.X("EUA spot at expiry (€/t):Q", title="Future EUA spot (€/t)"),
        y=alt.Y("Net purchase cost (€):Q", title="Allowance cost net of futures P&L (€)",
                scale=alt.Scale(zero=False)),
        color=alt.Color("Strategy:N", scale=alt.Scale(domain=["Unhedged", "Long futures hedge"],
                          range=["#f4ac80", "#62dfc9"])),
        tooltip=[alt.Tooltip("EUA spot at expiry (€/t):Q", format=".2f"),
                 "Strategy:N", alt.Tooltip("Net purchase cost (€):Q", format=",.0f")],
    )
    themed_chart(cost_chart, 350)
    st.caption("Same planned EUA volume in both lines. Assumes zero terminal spot–futures basis and closing-out / economically equivalent settlement at expiry; excludes trading fees and margin financing.")
    eq1, eq2 = st.columns(2)
    with eq1:
        st.markdown("**Without futures**")
        st.latex(r"C_{\mathrm{unhedged}}=Q\times S_T")
    with eq2:
        st.markdown("**With long futures**")
        st.latex(r"C_{\mathrm{hedged}}=Q S_T-N(1{,}000)(F_T-F_0)")
    futures_pnl = base_hedge["futures_pnl_eur"]
    pnl_words = f"earns {eur(futures_pnl)}" if futures_pnl >= 0 else f"loses {eur(-futures_pnl)}"
    st.success(f"At the **base scenario** of {eur(expected, 2)}/t, the futures position {pnl_words} if prices converge. Your net allowance bill becomes **{eur(base_hedge['hedged_eur'])}**, compared with **{eur(base_hedge['unhedged_eur'])}** without the hedge.")
    st.caption("A futures gain is not free money: if prices instead fall, a long futures position loses value, offsetting the benefit of cheaper allowances.")

with abatement_tab:
    st.markdown("### Cut emissions or buy EU allowances?")
    st.write("Each tonne of emissions you avoid saves one allowance. In this example, cheap reduction projects are done first, and marginal abatement costs **rise** as the company runs out of easy improvements.")
    ac1, ac2, ac3 = st.columns(3)
    ac1.metric("Cost-minimizing reduction", tonnes(ideal_cut))
    ac2.metric("EUAs still to buy", tonnes(ideal_case["remaining_tonnes"]))
    ac3.metric("Savings vs. no abatement", eur(buy_case["total_cost_eur"] - ideal_case["total_cost_eur"]))

    aa, bb = st.columns([1.7, 1])
    with aa:
        if capacity > 0:
            reductions = np.linspace(0, capacity, 120)
            mac_df = pd.DataFrame({"Tonnes abated": reductions,
                                   "Marginal cut cost (€/t)": [marginal_abatement_cost(float(x), capacity, mac_start, mac_end) for x in reductions]})
            mac_plot = alt.Chart(mac_df).mark_line(color="#62dfc9", strokeWidth=3).encode(
                x=alt.X("Tonnes abated:Q", title="Cumulative tonnes of emissions reduced"),
                y=alt.Y("Marginal cut cost (€/t):Q", title="Marginal cost / EUA spot (€/t)",
                        scale=alt.Scale(zero=False)),
                tooltip=[alt.Tooltip("Tonnes abated:Q", format=",.0f"),
                         alt.Tooltip("Marginal cut cost (€/t):Q", format=".2f")],
            )
            price_rule = alt.Chart(pd.DataFrame({"y": [expected]})).mark_rule(
                color="#f3be77", strokeDash=[6, 5], strokeWidth=2).encode(y="y:Q")
            cross_rule = alt.Chart(pd.DataFrame({"x": [ideal_cut]})).mark_rule(
                color="#8fbbf7", strokeDash=[3, 5], strokeWidth=2).encode(x="x:Q")
            themed_chart(mac_plot + price_rule + cross_rule, 325)
            st.caption("Teal = marginal abatement cost; gold dashed = hypothetical future EUA spot; blue vertical = optimal reduction. Intersection gives the cut/buy threshold.")
        else:
            st.info("Maximum feasible abatement is 0%; the company must purchase allowances for all emissions.")
    with bb:
        st.markdown("#### The economic rule")
        st.latex(r"\mathrm{Cut\ if:}\quad MAC(x)<P_{EUA}")
        st.write("Reduce emissions whenever the next tonne costs **less** to eliminate than an allowance. Otherwise, buy the EUA. A rising linear marginal-cost curve gives:")
        st.latex(r"MAC(x)=a+(b-a)\frac{x}{A_{\max}}")
        st.write(f"Here **a = {eur(mac_start, 2)}/t**, **b = {eur(mac_end, 2)}/t**, and maximum feasible reduction **A = {tonnes(capacity)}**.")
        st.caption("Abatement costs are modeled as the *area below* the MAC curve, not MAC × all tonnes.")

    st.markdown("#### Three compliance strategies at the base-price scenario")
    compare = pd.DataFrame([
        {"Approach": "Buy all allowances", "Reduce (t)": 0,
         "Abatement (€)": buy_case["abatement_cost_eur"],
         "EUAs (€)": buy_case["allowance_cost_eur"], "Total (€)": buy_case["total_cost_eur"]},
        {"Approach": "Planned cuts", "Reduce (t)": planned_cut,
         "Abatement (€)": planned_cost["abatement_cost_eur"],
         "EUAs (€)": planned_cost["allowance_cost_eur"], "Total (€)": planned_cost["total_cost_eur"]},
        {"Approach": "Cost-minimizing cuts", "Reduce (t)": ideal_cut,
         "Abatement (€)": ideal_case["abatement_cost_eur"],
         "EUAs (€)": ideal_case["allowance_cost_eur"], "Total (€)": ideal_case["total_cost_eur"]},
    ])
    st.dataframe(compare, hide_index=True, width="stretch",
                 column_config={"Reduce (t)": st.column_config.NumberColumn(format="%.0f"),
                                "Abatement (€)": st.column_config.NumberColumn(format="€%,.0f"),
                                "EUAs (€)": st.column_config.NumberColumn(format="€%,.0f"),
                                "Total (€)": st.column_config.NumberColumn(format="€%,.0f")})
    st.caption("This comparison excludes futures. Abatement is a physical cost-reduction choice; hedging is a separate financial price-risk choice. Re-size futures if the company's planned emissions change.")

with scenario_tab:
    st.markdown("### Three futures-price outcomes. One hedge put on today.")
    st.write("The hedge is fixed using *planned* abatement and today's chosen entry futures price. Then the company's future compliance price changes. This isolates how the contract cushions the price risk.")
    rows = []
    for title, price in [("Lower price", downside), ("Base case", expected), ("Higher price", upside)]:
        cash = hedge_cash_flows(planned_remaining, price, entry_futures, contracts)
        rows.append({
            "Scenario": title, "Expiry EUA spot (€/t)": price,
            "Allowance purchase (€)": cash["unhedged_eur"],
            "Long futures gain/(loss) (€)": cash["futures_pnl_eur"],
            "Net EUA bill (€)": cash["hedged_eur"],
            "Cutting program (€)": planned_cost["abatement_cost_eur"],
            "Total net compliance (€)": cash["hedged_eur"] + planned_cost["abatement_cost_eur"],
        })
    scenario_df = pd.DataFrame(rows)
    st.dataframe(scenario_df, width="stretch", hide_index=True,
                 column_config={"Expiry EUA spot (€/t)": st.column_config.NumberColumn(format="€%.2f"),
                                "Allowance purchase (€)": st.column_config.NumberColumn(format="€%,.0f"),
                                "Long futures gain/(loss) (€)": st.column_config.NumberColumn(format="€%,.0f"),
                                "Net EUA bill (€)": st.column_config.NumberColumn(format="€%,.0f"),
                                "Cutting program (€)": st.column_config.NumberColumn(format="€%,.0f"),
                                "Total net compliance (€)": st.column_config.NumberColumn(format="€%,.0f")})
    plot_df = scenario_df.melt(id_vars=["Scenario"], value_vars=["Allowance purchase (€)", "Net EUA bill (€)"],
                               var_name="Strategy", value_name="Cost (€)")
    bar = alt.Chart(plot_df).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X("Scenario:N", sort=["Lower price", "Base case", "Higher price"], title="Future price scenario"),
        xOffset="Strategy:N", y=alt.Y("Cost (€):Q", title="Allowance purchase cost (€)"),
        color=alt.Color("Strategy:N", scale=alt.Scale(domain=["Allowance purchase (€)", "Net EUA bill (€)"],
                          range=["#f4ac80", "#62dfc9"])),
        tooltip=["Scenario:N", "Strategy:N", alt.Tooltip("Cost (€):Q", format=",.0f")],
    )
    themed_chart(bar, 310)
    st.download_button("↓ Export the scenario table (CSV)", scenario_df.to_csv(index=False).encode("utf-8"),
                       file_name="eua_hedging_hypothetical_scenarios.csv", mime="text/csv")
    with st.expander("Assumptions, physical delivery & practical limitations", expanded=True):
        st.markdown("""
        - **No live market data.** Spot, rates, future EUA prices and company emissions are user-editable, invented demonstration assumptions.
        - **Long futures:** for a buyer, the gain is `contracts × 1,000 × (exit futures − entry futures)`. We set exit futures equal to the expiry spot price, assuming convergence and no basis mismatch.
        - **Exchange reality:** ICE EUA futures are *physically delivered*. The chart uses cash-equivalent P&L (or an equivalent closeout) to make the hedge intuitive. It is not a broker settlement statement or a guarantee of net cash timing.
        - **Excluded:** initial/variation margin and calls, margin financing, transaction costs, hedge accounting, taxes, free EUA allocations, banking constraints, reporting deadlines, changing emissions forecasts and liquidity.
        - **Abatement:** a smooth, linear marginal-cost schedule and known capacity. Actual projects have fixed costs, technical constraints, nonlinear costs and lead times.
        - **Model limitations:** constant interest/carry, zero basis, no counterparty/clearing risk analysis, no independently verified quote. A futures price is not a forecast of where spot *will* trade.
        """)
    st.caption("Sources for contract details and carry context: [ICE EUA futures specification](https://www.ice.com/products/197/EUA-Futures/specs) · [ESMA 2024 Carbon Markets Report](https://www.esma.europa.eu/sites/default/files/2024-10/ESMA50-43599798-10379_Carbon_markets_report_2024.pdf).")

st.divider()
st.caption("MSF 8615 · Derivatives · Illustrative educational application · This dashboard is not trading or compliance advice.")
