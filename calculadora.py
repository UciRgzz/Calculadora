import streamlit as st
import plotly.graph_objects as go
import numpy as np
import sympy as sp

st.set_page_config(
    page_title="CalcGraf Pro",
    page_icon="∫",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# =======================CSS===============
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

* { font-family: 'Inter', sans-serif; box-sizing: border-box; }

/* Sin scroll - todo en pantalla */
html, body { overflow: hidden !important; height: 100vh !important; }

.stApp, [data-testid="stAppViewContainer"] {
    background: #ffffff !important;
    height: 100vh !important;
    overflow: hidden !important;
}
[data-testid="stHeader"] { background: #ffffff !important; }

/* Quitar padding excesivo del contenedor principal */
[data-testid="stAppViewBlockContainer"] {
    padding-top: 0.5rem !important;
    padding-bottom: 0 !important;
    max-width: 100% !important;
}

/* Scrollbar oculta */
::-webkit-scrollbar { display: none; }

/* Inputs */
input[type="text"], input[type="number"] {
    background: #f8fafc !important;
    color: #0f172a !important;
    border: 1.5px solid #e2e8f0 !important;
    border-radius: 8px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.88rem !important;
}
input[type="text"]:focus, input[type="number"]:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.2) !important;
}

/* Labels compactos */
label {
    color: #0f172a !important;
    font-size: 0.68rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
}

/* Boton */
.stButton > button {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.6rem 1rem !important;
    font-size: 0.85rem !important;
    font-weight: 700 !important;
    width: 100% !important;
    box-shadow: 0 3px 12px rgba(99,102,241,0.3) !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(99,102,241,0.4) !important;
}

/* Tarjetas */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 14px !important;
    box-shadow: 0 2px 12px rgba(0,0,0,0.08) !important;
}

/* Tabs */
[data-testid="stTabs"] button {
    color: #1e293b !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    padding: 0.4rem 1rem !important;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    color: #6366f1 !important;
    border-bottom: 2px solid #6366f1 !important;
}
[data-testid="stTabsTabPanel"] {
    padding-top: 0.5rem !important;
}

/* Select */
[data-testid="stSelectbox"] > div > div {
    background: #f8fafc !important;
    border: 1.5px solid #e2e8f0 !important;
    border-radius: 8px !important;
    color: #0f172a !important;
}

/* Number input buttons */
[data-testid="stNumberInput"] button {
    background: #e2e8f0 !important;
    border: none !important;
    color: #0f172a !important;
    border-radius: 6px !important;
}

/* Toggle */
[data-testid="stToggle"] label { text-transform: none !important; font-size: 0.8rem !important; color: #0f172a !important; }

/* Slider */
[data-testid="stSlider"] { padding: 0 !important; }

/* Ocultar elementos innecesarios */
#MainMenu, footer, [data-testid="stToolbar"],
[data-testid="collapsedControl"] { display: none !important; }

/* Alertas */
[data-testid="stAlert"] {
    background: rgba(99,102,241,0.05) !important;
    border: 1px solid rgba(99,102,241,0.15) !important;
    border-radius: 10px !important;
    color: #4f46e5 !important;
}

/* Reducir gap entre elementos */
[data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] {
    margin-bottom: 0.5rem !important;
}
</style>
""", unsafe_allow_html=True)


# CONSTANTES
SYMPY_LOCALS = {
    'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan,
    'asin': sp.asin, 'acos': sp.acos, 'atan': sp.atan,
    'exp': sp.exp, 'log': sp.log, 'ln': sp.log,
    'sqrt': sp.sqrt, 'pi': sp.pi, 'e': sp.E,
    'abs': sp.Abs, 'sinh': sp.sinh, 'cosh': sp.cosh, 'tanh': sp.tanh,
}

COLORSCALES = {
    "Arcoiris (Jet)": "Jet",
    "Turbo": "Turbo",
    "Plasma": "Plasma",
    "Viridis": "Viridis",
    "Magma": "Magma",
    "Inferno": "Inferno",
    "RdBu (bicolor)": "RdBu",
    "Electric": "Electric",
}

COLORES_CURVA = {
    "Indigo": ("#818cf8", 99, 102, 241),
    "Rosa":   ("#fb7185", 251, 113, 133),
    "Cyan":   ("#22d3ee", 34, 211, 238),
    "Verde":  ("#4ade80", 74, 222, 128),
    "Amarillo": ("#fbbf24", 251, 191, 36),
}


#===========HELPERS HTML====================
def badge(texto):
    return (f'<p style="color:#6366f1;font-size:0.68rem;font-weight:700;'
            f'letter-spacing:0.12em;text-transform:uppercase;margin:0 0 0.4rem 0;">'
            f'{texto}</p>')

def fila_res(label, valor, color):
    return (f'<div style="display:flex;justify-content:space-between;align-items:center;'
            f'padding:0.35rem 0;border-bottom:1px solid #f1f5f9;">'
            f'<span style="color:#0f172a;font-size:0.78rem;">{label}</span>'
            f'<span style="color:{color};font-family:JetBrains Mono,monospace;'
            f'font-weight:600;font-size:0.78rem;max-width:55%;text-align:right;'
            f'word-break:break-all;">{valor}</span></div>')

def chip(texto):
    return (f'<span style="display:inline-block;background:rgba(99,102,241,0.08);'
            f'color:#6366f1;border:1px solid rgba(99,102,241,0.2);'
            f'border-radius:20px;padding:0.15rem 0.8rem;margin:0.1rem;'
            f'font-family:JetBrains Mono,monospace;font-size:0.8rem;">{texto}</span>')


#==========LOGICA MATEMATICA=======================
def analizar_2d(expr_str):
    x = sp.Symbol('x')
    try:
        expr = sp.sympify(expr_str, locals=SYMPY_LOCALS)
        simp  = sp.simplify(expr)
        deriv = sp.simplify(sp.diff(expr, x))
        try:
            integ = str(sp.simplify(sp.integrate(expr, x))) + " + C"
        except Exception:
            integ = "No calculable"
        try:
            raices_raw = sp.solve(expr, x)
            raices = []
            for r in raices_raw:
                try:
                    v = complex(r)
                    raices.append(f"x = {float(v.real):.4f}" if abs(v.imag) < 1e-9 else f"x ≈ {v:.3f}")
                except Exception:
                    raices.append(str(r))
        except Exception:
            raices = ["No calculable"]
        try:
            lp = str(sp.limit(expr, x,  sp.oo))
            ln_ = str(sp.limit(expr, x, -sp.oo))
        except Exception:
            lp = ln_ = "?"
        return dict(simplificada=str(simp), derivada=str(deriv), integral=integ,
                    raices=raices, lim_pos=lp, lim_neg=ln_, expr=expr, error=None)
    except Exception as e:
        return dict(error=str(e))


def plot_2d(expr_sympy, xmin, xmax, mostrar_deriv, mostrar_area, color_nombre):
    x_sym = sp.Symbol('x')
    f_num = sp.lambdify(x_sym, expr_sympy, modules=['numpy'])
    xs = np.linspace(xmin, xmax, 1200)
    try:
        ys = np.array(f_num(xs), dtype=float)
        ys = np.where(np.abs(ys) > 1e8, np.nan, ys)
    except Exception:
        return None

    hex_c, r, g, b = COLORES_CURVA.get(color_nombre, ("#818cf8", 129, 140, 248))

    fig = go.Figure()

    if mostrar_area:
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode='lines', fill='tozeroy',
            fillcolor=f'rgba({r},{g},{b},0.1)',
            line=dict(width=0), showlegend=False, hoverinfo='skip',
        ))

    fig.add_trace(go.Scatter(
        x=xs, y=ys, mode='lines', name='f(x)',
        line=dict(color=hex_c, width=3),
        hovertemplate='<b>x</b> = %{x:.3f}<br><b>f(x)</b> = %{y:.3f}<extra></extra>',
    ))

    if mostrar_deriv:
        try:
            yd = np.array(
                sp.lambdify(x_sym, sp.diff(expr_sympy, x_sym), modules=['numpy'])(xs),
                dtype=float,
            )
            yd = np.where(np.abs(yd) > 1e8, np.nan, yd)
            fig.add_trace(go.Scatter(
                x=xs, y=yd, mode='lines', name="f'(x)",
                line=dict(color='#fb7185', width=2, dash='dot'),
                hovertemplate="<b>x</b> = %{x:.3f}<br><b>f'(x)</b> = %{y:.3f}<extra></extra>",
            ))
        except Exception:
            pass

    fig.add_hline(y=0, line_color='#e2e8f0', line_width=1.5)
    fig.add_vline(x=0, line_color='#e2e8f0', line_width=1.5)

    fig.update_layout(
        paper_bgcolor='#ffffff', plot_bgcolor='#f8fafc',
        font=dict(color='#64748b', family='JetBrains Mono', size=11),
        xaxis=dict(gridcolor='#f1f5f9', zerolinecolor='#e2e8f0',
                   title=dict(text='x', font=dict(color='#94a3b8', size=11)),
                   tickfont=dict(color='#94a3b8')),
        yaxis=dict(gridcolor='#f1f5f9', zerolinecolor='#e2e8f0',
                   title=dict(text='f(x)', font=dict(color='#94a3b8', size=11)),
                   tickfont=dict(color='#94a3b8')),
        legend=dict(bgcolor='rgba(255,255,255,0.9)', bordercolor='#e2e8f0',
                    borderwidth=1, font=dict(color='#475569', size=11), x=0.01, y=0.99),
        hovermode='x unified',
        hoverlabel=dict(bgcolor='#ffffff', bordercolor='#e2e8f0',
                        font=dict(color='#1e293b', size=11)),
        margin=dict(l=40, r=15, t=20, b=40),
        height=360,
    )
    return fig


def plot_3d(fxy_str, xmin, xmax, ymin, ymax, res, colorscale, opacidad):
    x_s, y_s = sp.symbols('x y')
    try:
        expr = sp.sympify(fxy_str, locals={**SYMPY_LOCALS, 'x': x_s, 'y': y_s})
        f_num = sp.lambdify((x_s, y_s), expr, modules=['numpy'])

        xs = np.linspace(xmin, xmax, res)
        ys = np.linspace(ymin, ymax, res)
        X, Y = np.meshgrid(xs, ys)
        try:
            with np.errstate(all='ignore'):
                Z = f_num(X, Y)
            Z = np.array(Z, dtype=complex)
            Z = np.where(np.isfinite(Z) & (np.abs(Z.imag) < 1e-9), Z.real.astype(float), np.nan)
            Z = np.where(np.abs(Z) > 1e6, np.nan, Z).astype(float)
        except Exception as e:
            print(f"ERROR Z: {e}")
            return f"error_z:{e}"

        fig = go.Figure()

        fig.add_trace(go.Surface(
            x=X, y=Y, z=Z,
            colorscale=colorscale,
            opacity=opacidad,
            # Malla visible sobre la superficie (estilo CalcPlot3D)
            contours=dict(
                x=dict(show=True, color='rgba(0,0,0,0.20)', width=1),
                y=dict(show=True, color='rgba(0,0,0,0.20)', width=1),
                z=dict(show=False),
            ),
            lighting=dict(ambient=0.8, diffuse=0.8, specular=0.1,
                          roughness=0.8, fresnel=0.1),
            lightposition=dict(x=500, y=500, z=2000),
            showscale=True,
            colorbar=dict(
                thickness=14, len=0.6,
                bgcolor='rgba(255,255,255,0.9)',
                bordercolor='#cccccc',
                tickfont=dict(color='#333333', size=10),
                title=dict(text='z', font=dict(color='#333', size=11)),
            ),
            hovertemplate='x=%{x:.2f}  y=%{y:.2f}  z=%{z:.3f}<extra></extra>',
        ))

        ax_style = dict(
            backgroundcolor='rgba(240,240,240,0.6)',
            gridcolor='rgba(100,100,100,0.3)',
            gridwidth=1,
            zerolinecolor='rgba(0,0,0,0.4)',
            showbackground=True,
            tickfont=dict(color='#444', size=9),
            linecolor='#888',
            linewidth=2,
        )

        fig.update_layout(
            paper_bgcolor='#ffffff',
            scene=dict(
                bgcolor='#ffffff',
                xaxis=dict(**ax_style, title=dict(text='X', font=dict(color='#333', size=12))),
                yaxis=dict(**ax_style, title=dict(text='Y', font=dict(color='#333', size=12))),
                zaxis=dict(**ax_style, title=dict(text='Z', font=dict(color='#333', size=12))),
                camera=dict(eye=dict(x=1.6, y=1.6, z=1.2), up=dict(x=0, y=0, z=1)),
                aspectmode='auto',
            ),
            margin=dict(l=0, r=0, t=10, b=0),
            height=480,
            hoverlabel=dict(bgcolor='#ffffff', bordercolor='#cccccc',
                            font=dict(color='#1e293b', size=11)),
        )
        return fig
    except Exception as e:
        print(f"ERROR 3D: {e}")
        return f"error_outer:{e}"


#=================HEADER============================
st.markdown("""
<div style="
    text-align:center;
    padding:0.8rem 0 0.6rem 0;
    border-bottom:1px solid #c8d0db;
    margin-bottom:0.4rem;
">
  <span style="font-size:1.6rem;font-weight:800;letter-spacing:-0.02em;color:#1e293b;">Calc</span><span style="font-size:1.6rem;font-weight:800;color:#6366f1;">Graf</span><span style="font-size:1.6rem;font-weight:800;letter-spacing:-0.02em;color:#1e293b;"> Pro</span>
  <span style="color:#1e293b;font-size:0.68rem;margin-left:1rem;letter-spacing:0.18em;font-weight:600;vertical-align:middle;text-transform:uppercase;">
      CALCULADORA 2D &amp; 3D
  </span>
</div>
""", unsafe_allow_html=True)


# TABS
tab2d, tab3d = st.tabs(["  📈  Grafica 2D  ", "  🌐  Superficie 3D  "])


# TAB 2D
with tab2d:
    col_l, col_r = st.columns([1, 2.2], gap="large")

    with col_l:
        with st.container(border=True):
            st.markdown(badge("Funcion f(x)"), unsafe_allow_html=True)
            fx_str = st.text_input(
                "Funcion f(x)", value="x**2 + x - 2",
                placeholder="x**2 + sin(x)...",
                label_visibility="collapsed", key="fx2d",
            )
            st.markdown("""
            <p style="color:#0f172a;font-size:0.72rem;margin:0.4rem 0 0 0;line-height:1.7;">
            <code style="background:#f1f5f9;color:#6366f1;padding:1px 5px;border-radius:3px;">x**2</code> potencia &nbsp;
            <code style="background:#f1f5f9;color:#6366f1;padding:1px 5px;border-radius:3px;">2*x</code> multiplicar<br>
            <code style="background:#f1f5f9;color:#6366f1;padding:1px 5px;border-radius:3px;">sin cos tan exp log sqrt</code>
            </p>""", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(badge("Rango de X"), unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            with c1:
                xmin2d = st.number_input("X min", value=-10.0, step=1.0, format="%.1f", key="xmin2d")
            with c2:
                xmax2d = st.number_input("X max", value=10.0,  step=1.0, format="%.1f", key="xmax2d")

        with st.container(border=True):
            st.markdown(badge("Opciones"), unsafe_allow_html=True)
            color_curva  = st.selectbox("Color", list(COLORES_CURVA.keys()), key="col2d")
            mostrar_deriv = st.toggle("Mostrar derivada f'(x)", value=False)
            mostrar_area  = st.toggle("Mostrar area bajo la curva", value=False)

        st.button("Calcular y Graficar", key="btn2d")

    with col_r:
        if fx_str.strip():
            if xmin2d >= xmax2d:
                st.error("X min debe ser menor que X max.")
            else:
                res = analizar_2d(fx_str)
                if res["error"]:
                    st.error(f"Error: {res['error']}")
                    st.info("Usa `x**2` para potencias y `2*x` para multiplicar.")
                else:
                    fig = plot_2d(res["expr"], xmin2d, xmax2d,
                                  mostrar_deriv, mostrar_area, color_curva)
                    if fig:
                        st.plotly_chart(fig, width='stretch')

                    with st.container(border=True):
                        st.markdown(badge("Analisis"), unsafe_allow_html=True)
                        _, r_rgb, g_rgb, b_rgb = COLORES_CURVA[color_curva]
                        st.markdown(
                            f'<p style="font-size:1.4rem;font-weight:800;'
                            f'color:rgba({r_rgb},{g_rgb},{b_rgb},1);'
                            f'font-family:JetBrains Mono,monospace;margin:0.2rem 0 0.6rem 0;">'
                            f'f(x) = {res["simplificada"]}</p>',
                            unsafe_allow_html=True,
                        )
                        for lbl, val, clr in [
                            ("f'(x) — Derivada",   res["derivada"],  "#818cf8"),
                            ("∫f(x)dx — Integral", res["integral"],  "#34d399"),
                            ("lim x → +∞",         res["lim_pos"],   "#fbbf24"),
                            ("lim x → −∞",         res["lim_neg"],   "#fbbf24"),
                        ]:
                            st.markdown(fila_res(lbl, val, clr), unsafe_allow_html=True)

                        st.markdown("<div style='margin-top:1rem;'>", unsafe_allow_html=True)
                        st.markdown(badge("Raices — f(x) = 0"), unsafe_allow_html=True)
                        if res["raices"]:
                            st.markdown(" ".join(chip(r) for r in res["raices"]), unsafe_allow_html=True)
                        else:
                            st.markdown('<span style="color:#1e3a5f;font-size:0.85rem;">Sin raices reales</span>', unsafe_allow_html=True)
                        st.markdown("</div>", unsafe_allow_html=True)


#===================TAB 3D=========================
with tab3d:
    col_l3, col_r3 = st.columns([1, 2.4], gap="large")

    with col_l3:
        with st.container(border=True):
            st.markdown(badge("Funcion f(x, y)"), unsafe_allow_html=True)
            fxy_str = st.text_input(
                "Funcion f(x,y)", value="sin(sqrt(x**2 + y**2))",
                placeholder="sin(x)*cos(y)...",
                label_visibility="collapsed", key="fxy3d",
            )
            st.markdown("""
            <p style="color:#0f172a;font-size:0.72rem;margin:0.4rem 0 0 0;line-height:1.9;">
            <code style="background:#f1f5f9;color:#6366f1;padding:1px 5px;border-radius:3px;">sin(x)*cos(y)</code><br>
            <code style="background:#f1f5f9;color:#6366f1;padding:1px 5px;border-radius:3px;">x**2 - y**2</code><br>
            <code style="background:#f1f5f9;color:#6366f1;padding:1px 5px;border-radius:3px;">exp(-(x**2+y**2))</code><br>
            <code style="background:#f1f5f9;color:#6366f1;padding:1px 5px;border-radius:3px;">sin(sqrt(x**2+y**2))</code>
            </p>""", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(badge("Rango de Ejes"), unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            with c1:
                xmin3d = st.number_input("X min", value=-5.0, step=1.0, format="%.1f", key="xmin3d")
                ymin3d = st.number_input("Y min", value=-5.0, step=1.0, format="%.1f", key="ymin3d")
            with c2:
                xmax3d = st.number_input("X max", value=5.0, step=1.0, format="%.1f", key="xmax3d")
                ymax3d = st.number_input("Y max", value=5.0, step=1.0, format="%.1f", key="ymax3d")
            resolucion = st.slider("Resolucion de la malla", 30, 120, 70, step=10)

        with st.container(border=True):
            st.markdown(badge("Estilo Visual"), unsafe_allow_html=True)
            escala    = st.selectbox("Escala de color", list(COLORSCALES.keys()), key="escala3d")
            opacidad  = st.slider("Opacidad", 0.3, 1.0, 0.92, step=0.02)

        st.button("Graficar Superficie 3D", key="btn3d")

    with col_r3:
        if fxy_str.strip():
            if xmin3d >= xmax3d or ymin3d >= ymax3d:
                st.error("Los valores min deben ser menores que max.")
            else:
                fig3d = plot_3d(
                    fxy_str, xmin3d, xmax3d, ymin3d, ymax3d,
                    resolucion, COLORSCALES[escala], opacidad,
                )
                if isinstance(fig3d, str) and fig3d.startswith("error"):
                    st.error(f"Error: {fig3d}")
                    st.info("Usa `x**2`, `y**2`, `sin(x)`, `cos(y)`, `sqrt(x**2+y**2)`, etc.")
                else:
                    st.plotly_chart(fig3d, width='stretch')

                    # Derivadas parciales
                    with st.container(border=True):
                        st.markdown(badge("Derivadas Parciales"), unsafe_allow_html=True)
                        x_s, y_s = sp.symbols('x y')
                        try:
                            expr_s = sp.sympify(fxy_str, locals={**SYMPY_LOCALS, 'x': x_s, 'y': y_s})
                            dx = str(sp.simplify(sp.diff(expr_s, x_s)))
                            dy = str(sp.simplify(sp.diff(expr_s, y_s)))
                        except Exception:
                            dx = dy = "No calculable"

                        st.markdown(fila_res("∂f/∂x — Derivada parcial en x", dx, "#818cf8"), unsafe_allow_html=True)
                        st.markdown(fila_res("∂f/∂y — Derivada parcial en y", dy, "#34d399"), unsafe_allow_html=True)

                        st.markdown("""
                        <p style="color:#0f172a;font-size:0.72rem;text-align:center;margin:1rem 0 0 0;letter-spacing:0.05em;">
                        🖱 Arrastra para rotar &nbsp;·&nbsp; Scroll para zoom &nbsp;·&nbsp; Doble clic para resetear vista
                        </p>""", unsafe_allow_html=True)


