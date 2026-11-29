import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

# --- 1. HUD THEME CSS INJECTION ---
st.set_page_config(
    page_title="BSEE Lab HUD", layout="wide", initial_sidebar_state="collapsed"
)

hud_style = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Share Tech Mono', monospace !important;
        background-color: #050A12 !important; 
        color: #00E5FF !important; 
    }
    
    header {visibility: hidden;}
    
    .hud-header {
        display: flex; 
        justify-content: space-between; 
        border-bottom: 2px solid #005577; 
        padding-bottom: 10px;
        margin-top: -40px;
        margin-bottom: 20px;
    }
    .hud-title-main { color: #00E5FF; font-size: 24px; font-weight: bold; letter-spacing: 2px; }
    .hud-status { color: #00FF00; font-size: 14px; letter-spacing: 1px; align-self: flex-end;}
    
    .bracket-header {
        color: #00E5FF;
        font-size: 16px;
        margin-bottom: 10px;
        letter-spacing: 1px;
    }
    
    .hud-panel {
        background-color: #08111D;
        border: 1px solid #005577;
        padding: 15px;
        box-shadow: inset 0 0 10px rgba(0, 229, 255, 0.05);
        border-radius: 2px;
        height: 100%;
    }
    
    .output-value {
        font-size: 32px;
        font-weight: bold;
        color: #FFFFFF;
        text-align: right;
    }
    .output-unit { color: #00E5FF; font-size: 18px; }
    .output-label { color: #4B6E8C; font-size: 12px; letter-spacing: 1px; }
    
    @keyframes pulse {
        0% { color: #00FF00; text-shadow: 0 0 5px #00FF00; }
        50% { color: #005500; text-shadow: none; }
        100% { color: #00FF00; text-shadow: 0 0 5px #00FF00; }
    }
    .live-status {
        animation: pulse 2s infinite;
        font-weight: bold;
        text-align: center;
        padding: 10px;
        border: 1px solid #00FF00;
        margin-top: 10px;
    }
</style>
"""
st.markdown(hud_style, unsafe_allow_html=True)


# --- 2. INTEGRATED TEST CALCULATIONS ---
def oc_test(V_oc, I_oc, P_oc):
    """O.C. test calculations with guard rails against zero division."""
    if V_oc <= 0 or I_oc <= 0:
        return 0.0, 0.0, 0.0
    cos_theta0 = P_oc / (V_oc * I_oc)
    cos_theta0 = np.clip(cos_theta0, 0.0, 1.0)
    I_c = I_oc * cos_theta0
    I_m = I_oc * np.sqrt(max(1.0 - cos_theta0**2, 0.0))
    Rc = V_oc / I_c if I_c > 0 else 0.0
    Xm = V_oc / I_m if I_m > 0 else 0.0
    return Rc, Xm, cos_theta0


def sc_test(V_sc, I_sc, P_sc):
    """S.C. test calculations with guard rails against zero division."""
    if I_sc <= 0 or V_sc <= 0:
        return 0.0, 0.0, 0.0
    Zeq = V_sc / I_sc
    Req = P_sc / (I_sc**2)
    Xeq = np.sqrt(max(Zeq**2 - Req**2, 0.0))
    return Req, Xeq, Zeq


# --- 3. HUD MATPLOTLIB VISUALIZATION ---
def draw_magnetic_core(Vp, Vs, turns_ratio):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    fig.patch.set_facecolor("#08111D")
    ax.set_facecolor("#08111D")
    ax.axis("off")

    C_CYAN, C_ORANGE, C_CORE, C_BORDER = (
        "#00E5FF",
        "#FF8C00",
        "#111827",
        "#1F2937",
    )

    for x in np.arange(0, 9, 0.5):
        for y in np.arange(0, 5, 0.5):
            ax.plot(x, y, marker=".", color="#005577", markersize=1, alpha=0.5)

    ax.add_patch(
        patches.Rectangle(
            (1.5, 0.6), 5.0, 2.8, fill=False, ec=C_CYAN, ls=":", lw=1.5
        )
    )
    ax.add_patch(
        patches.Rectangle(
            (2.0, 1.0), 4.0, 2.0, fill=True, fc=C_CORE, ec=C_BORDER, lw=2
        )
    )
    ax.add_patch(
        patches.Rectangle(
            (2.8, 1.4), 2.4, 1.2, fill=True, fc="#08111D", ec=C_BORDER, lw=2
        )
    )

    for i in np.linspace(0.8, 3.2, 12):
        ax.add_patch(
            patches.Ellipse(
                (2.0, i),
                width=0.8,
                height=0.15,
                fill=True,
                fc=C_ORANGE,
                ec="black",
                lw=1,
            )
        )
    for i in np.linspace(1.2, 2.8, 8):
        ax.add_patch(
            patches.Ellipse(
                (6.0, i),
                width=0.8,
                height=0.15,
                fill=True,
                fc=C_ORANGE,
                ec="black",
                lw=1,
            )
        )

    ax.plot(
        [1.0, 1.6], [3.2, 3.2], color=C_CYAN, lw=2, marker="o", markevery=[0]
    )
    ax.plot(
        [1.0, 1.6], [0.8, 0.8], color=C_CYAN, lw=2, marker="o", markevery=[0]
    )
    ax.plot(
        [6.4, 7.0], [2.8, 2.8], color=C_CYAN, lw=2, marker="o", markevery=[1]
    )
    ax.plot(
        [6.4, 7.0], [1.2, 1.2], color=C_CYAN, lw=2, marker="o", markevery=[1]
    )

    ax.text(
        4.0,
        2.0,
        "Φ FLUX",
        color=C_CYAN,
        ha="center",
        va="center",
        bbox=dict(
            facecolor="#08111D", edgecolor=C_CYAN, boxstyle="square,pad=0.3"
        ),
    )

    primary_turns = int(100 * turns_ratio)
    ax.text(
        0.8,
        2.0,
        f"PRIMARY COIL\nTURNS : {primary_turns} T\nINPUT : {Vp:.0f} V",
        color=C_CYAN,
        ha="right",
        va="center",
        fontsize=9,
    )
    ax.text(
        7.2,
        2.0,
        f"SECONDARY\nTURNS : 100\nOUTPUT: {Vs:.1f} V",
        color=C_CYAN,
        ha="left",
        va="center",
        fontsize=9,
    )
    ax.text(
        1,
        0.2,
        "SYS.ID: BSEE-TR-09 // MAGNETIC VISUALIZATION: ACTIVE",
        color="#4B6E8C",
        fontsize=8,
    )

    return fig


# --- 4. HUD LAYOUT ASSEMBLY ---
st.markdown(
    """
<div class="hud-header">
    <div class="hud-title-main">/// BSEE TRANSFORMER LABORATORY ASSESSMENT</div>
    <div class="hud-status">ACADEMIC INSTITUTION: BICOL UNIVERSITY | SYSTEM: ONLINE | STATUS: NOMINAL</div>
</div>
""",
    unsafe_allow_html=True,
)

# Top Section
top_left, top_mid, top_right = st.columns([2, 1, 1.2])

with top_mid:
    st.markdown(
        '<div class="bracket-header">[ SIMULATION PARAMETERS ]</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="hud-panel">', unsafe_allow_html=True)

    S_rated = st.slider(
        "RATED POWER (kVA)",
        min_value=1.0,
        max_value=200.0,
        value=10.0,
        step=1.0,
    )
    V_HV = st.slider(
        "PRIMARY VOLTAGE HV (V)",
        min_value=120.0,
        max_value=13800.0,
        value=2400.0,
        step=10.0,
    )
    V_LV = st.slider(
        "SECONDARY VOLTAGE LV (V)",
        min_value=12.0,
        max_value=600.0,
        value=240.0,
        step=1.0,
    )
    load_pct = st.slider(
        "LOAD PERCENTAGE (%)", min_value=0, max_value=125, value=100, step=5
    )

    st.markdown("</div>", unsafe_allow_html=True)

# Bottom Section
bot_left, bot_right = st.columns([2, 2.2])

with bot_left:
    st.markdown(
        '<div class="bracket-header">[ LABORATORY SENSOR DATA ENTRY ]</div>',
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            "<span style='color:#00E5FF; font-size:12px;'>OPEN CIRCUIT (LV SIDE)</span>",
            unsafe_allow_html=True,
        )
        V_oc = st.slider(
            "Voc (Volts)", min_value=12.0, max_value=600.0, value=240.0, step=1.0
        )
        I_oc = st.slider(
            "Ioc (Amps)", min_value=0.1, max_value=20.0, value=3.20, step=0.01
        )
        P_oc = st.slider(
            "Poc (Watts)", min_value=10.0, max_value=1000.0, value=180.0, step=1.0
        )
    with c2:
        st.markdown(
            "<span style='color:#FF8C00; font-size:12px;'>SHORT CIRCUIT (HV SIDE)</span>",
            unsafe_allow_html=True,
        )
        V_sc = st.slider(
            "Vsc (Volts)", min_value=1.0, max_value=500.0, value=96.0, step=1.0
        )
        I_sc = st.slider(
            "Isc (Amps)", min_value=0.1, max_value=100.0, value=4.17, step=0.01
        )
        P_sc = st.slider(
            "Psc (Watts)", min_value=10.0, max_value=3000.0, value=240.0, step=1.0
        )

    st.markdown(
        '<div class="live-status">>> LIVE REAL-TIME TELEMETRY ACTIVE <<</div>',
        unsafe_allow_html=True,
    )

# --- 5. COMPUTE REAL-TIME TEST METRICS ---
a = V_HV / V_LV if V_LV else 1.0

# Calculate OC Parameters (LV side)
Rc, Xm, pf0 = oc_test(V_oc, I_oc, P_oc)

# Calculate SC Parameters (HV side)
Req, Xeq, Zeq = sc_test(V_sc, I_sc, P_sc)

# Refer SC parameters to LV side
Req_LV = Req / (a**2)
Xeq_LV = Xeq / (a**2)

# Refer OC parameters to HV side
Rc_HV = Rc * (a**2)
Xm_HV = Xm * (a**2)

# Efficiency & Performance Calculations
P_out = (load_pct / 100) * (S_rated * 1000) * 0.8
P_cu = ((load_pct / 100) ** 2) * P_sc
efficiency = (
    (P_out / (P_out + P_oc + P_cu)) * 100 if (P_out + P_oc + P_cu) > 0 else 0
)

# Render Left Diagram
with top_left:
    st.markdown(
        '<div class="bracket-header">[ MAGNETIC CIRCUIT VISUALIZATION ]</div>',
        unsafe_allow_html=True,
    )
    st.pyplot(draw_magnetic_core(V_HV, V_LV, a))

# Render Top Right Visual Cards
with top_right:
    st.markdown('<div style="height: 35px;"></div>', unsafe_allow_html=True)

    def metric_hud(label, value, unit):
        return f"""
        <div class="hud-panel" style="margin-bottom: 10px;">
            <div class="output-label">{label}</div>
            <div class="output-value">{value} <span class="output-unit">{unit}</span></div>
        </div>
        """

    st.markdown(
        metric_hud("TURNS RATIO (a = N1/N2)", f"{a:.2f}", ": 1"),
        unsafe_allow_html=True,
    )
    st.markdown(
        metric_hud("OPEN CIRCUIT PF (pf0)", f"{pf0:.3f}", "lag"),
        unsafe_allow_html=True,
    )
    st.markdown(
        metric_hud("SYSTEM EFFICIENCY", f"{efficiency:.2f}", "%"),
        unsafe_allow_html=True,
    )

# Render Assessment Output Panel
with bot_right:
    st.markdown(
        '<div class="bracket-header">[ ACADEMIC ASSESSMENT OUTPUT ]</div>',
        unsafe_allow_html=True,
    )

    out_html = f"""
    <div class="hud-panel" style="font-family: 'Share Tech Mono', monospace; color: #4B6E8C;">
        <span style="color: #00FF00;">>> EXECUTING MATRIX COMPUTATION... COMPUTED OK.</span><br><br>
        <span style="color: #00E5FF;">[ OPEN CIRCUIT TEST (LV SIDE) ]</span><br>
        Core Loss (P_oc)      : <span style="color: #FFFFFF;">{P_oc:.2f} W</span><br>
        Core Resistance (Rc)  : <span style="color: #FFFFFF;">{Rc:.2f} Ω</span><br>
        Mag Reactance (Xm)    : <span style="color: #FFFFFF;">{Xm:.2f} Ω</span><br>
        Power Factor (pf0)    : <span style="color: #FFFFFF;">{pf0:.3f}</span><br><br>
        <span style="color: #FF8C00;">[ SHORT CIRCUIT TEST (HV SIDE) ]</span><br>
        Copper Loss (P_sc)    : <span style="color: #FFFFFF;">{P_sc:.2f} W</span><br>
        Equiv Impedance (Zeq) : <span style="color: #FFFFFF;">{Zeq:.3f} Ω</span><br>
        Equiv Resistance (Req): <span style="color: #FFFFFF;">{Req:.3f} Ω</span><br>
        Equiv Reactance (Xeq) : <span style="color: #FFFFFF;">{Xeq:.3f} Ω</span><br><br>
        <span style="color: #00E5FF;">[ REFERRED PARAMETERS ]</span><br>
        LV-Referred Req'      : <span style="color: #FFFFFF;">{Req_LV:.4f} Ω</span><br>
        LV-Referred Xeq'      : <span style="color: #FFFFFF;">{Xeq_LV:.4f} Ω</span><br>
        HV-Referred Rc'       : <span style="color: #FFFFFF;">{Rc_HV:.2f} Ω</span><br>
        HV-Referred Xm'       : <span style="color: #FFFFFF;">{Xm_HV:.2f} Ω</span><br><br>
        <span style="color: #00FF00;">>> SYSTEM STATUS: NOMINAL</span>
    </div>
    """
    st.markdown(out_html, unsafe_allow_html=True)