# =====================================================================
# Bike Sharing Dashboard (v3)
# Susunan section mengikuti dashboard awal:
# Daily Rents -> User Analysis -> Time Based Pattern -> Environmental Factors
# Dataset : Capital Bikeshare (Washington D.C.), harian 2011-2012
# =====================================================================
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title='Bike Sharing Dashboard', page_icon='🚲', layout='wide')

# ---------------------------------------------------------------------
# DESIGN TOKENS
# ---------------------------------------------------------------------
INK, MUTED, LINE, BG = '#14213D', '#6B7A90', '#E6EAF2', '#F4F6FA'
BLUE, ORANGE, SOFT = '#2563EB', '#FF8A3D', '#D3DCEB'   # registered, casual, bar non-highlight
FONT = 'Manrope, sans-serif'

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;700;800&display=swap');
html, body, .stApp, [class*="css"] {{ font-family: {FONT}; color: {INK}; }}
.stApp {{ background: {BG}; }}
[data-testid="stToolbar"], #MainMenu, footer {{ visibility: hidden; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 1.6rem; max-width: 1240px; }}
section[data-testid="stSidebar"] {{ background: #fff; border-right: 1px solid {LINE}; }}

h1.title {{ font-weight: 800; font-size: 2.3rem; margin: 0; letter-spacing: -.02em; }}
p.sub {{ color: {MUTED}; margin: .2rem 0 .9rem 0; }}
.road {{ height: 3px; border-radius: 2px; margin-bottom: .6rem;
         background: repeating-linear-gradient(90deg, {INK} 0 16px, transparent 16px 28px); opacity: .85; }}

.sec {{ font-weight: 800; font-size: 1.3rem; margin: 2rem 0 .7rem; display: flex; align-items: center; gap: .6rem; }}
.sec::before {{ content: ''; width: 10px; height: 22px; border-radius: 6px; background: {BLUE}; }}

div[class*="st-key-card_"] {{
    background: #fff; border: 1px solid {LINE}; border-radius: 18px; padding: 1rem 1.2rem .5rem;
}}
.ct {{ font-weight: 700; font-size: 1rem; }}
.ct span {{ color: {MUTED}; font-weight: 500; font-size: .8rem; margin-left: .5rem; }}

.m {{ border-left: 3px solid {SOFT}; padding: .1rem 0 .1rem .9rem; }}
.m.blue {{ border-color: {BLUE}; }} .m.orange {{ border-color: {ORANGE}; }}
.m .l {{ color: {MUTED}; font-size: .85rem; font-weight: 600; }}
.m .v {{ font-weight: 800; font-size: 2rem; letter-spacing: -.02em; line-height: 1.2; }}
.m .d {{ font-size: .8rem; font-weight: 700; color: #178a4c; }}
.m .d.down {{ color: #c2392b; }} .m .d.flat {{ color: {MUTED}; font-weight: 500; }}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------
# DATA
# ---------------------------------------------------------------------
SEASONS = {1: 'Spring', 2: 'Summer', 3: 'Fall', 4: 'Winter'}
WEATHER = {1: 'Clear', 2: 'Mist', 3: 'Light rain', 4: 'Heavy rain'}
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
WD, WE = 'Working day', 'Weekend / holiday'


@st.cache_data
def load_data():
    df = pd.read_csv(Path(__file__).parent / 'day_df.csv', parse_dates=['dteday'])
    df['season_name'] = df['season'].map(SEASONS)
    df['weather_name'] = df['weathersit'].map(WEATHER)
    df['month_name'] = df['mnth'].map(dict(enumerate(MONTHS, 1)))
    df['daytype'] = df['workingday'].map({1: WD, 0: WE})
    return df


all_df = load_data()
dmin, dmax = all_df.dteday.min().date(), all_df.dteday.max().date()

with st.sidebar:
    st.markdown('### 🚲 Bikeshare')
    rng = st.date_input('Date range', value=(dmin, dmax), min_value=dmin, max_value=dmax)

if not (isinstance(rng, (list, tuple)) and len(rng) == 2):
    st.info('Pick an end date.')
    st.stop()

start, end = pd.Timestamp(rng[0]), pd.Timestamp(rng[1])
df = all_df[all_df.dteday.between(start, end)]
if df.empty:
    st.warning('No data for this range.')
    st.stop()

# periode pembanding: panjang sama, tepat sebelum periode terpilih
n = (end - start).days + 1
p_start = start - pd.Timedelta(days=n)
prev = all_df[all_df.dteday.between(p_start, start - pd.Timedelta(days=1))] if p_start.date() >= dmin else None


# ---------------------------------------------------------------------
# HELPER
# ---------------------------------------------------------------------
def card(name):
    return st.container(border=True, key=f'card_{name}')


def head(title, sub=''):
    st.markdown(f'<div class="ct">{title}<span>{sub}</span></div>', unsafe_allow_html=True)


def section(title):
    st.markdown(f'<div class="sec">{title}</div>', unsafe_allow_html=True)


def show(fig):
    st.plotly_chart(fig, width='stretch', config={'displayModeBar': False})


def base(fig, h):
    fig.update_layout(height=h, margin=dict(l=0, r=0, t=10, b=0), showlegend=False,
                      paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                      font=dict(family=FONT, color=INK, size=13),
                      hoverlabel=dict(bgcolor='white', font_family=FONT))
    return fig


def legend_top(fig):
    fig.update_layout(showlegend=True, legend=dict(orientation='h', y=1.15, x=0, title=None))
    return fig


def metric(label, value, note='', color=''):
    return f'<div class="m {color}"><div class="l">{label}</div><div class="v">{value}</div>{note}</div>'


def delta(cur, old):
    if old is None or old == 0:
        return '<div class="d flat">&nbsp;</div>'
    c = (cur / old - 1) * 100
    return f'<div class="d {"" if c >= 0 else "down"}">{"▲" if c >= 0 else "▼"} {abs(c):.1f}% vs prior period</div>'


def bars(col, order, h=300):
    """Bar rata-rata sewa per hari; bar tertinggi di-highlight biru."""
    d = df.groupby(col).cnt.agg(avg='mean', days='count').reindex(order).dropna().reset_index()
    top = d.avg.idxmax()
    fig = go.Figure(go.Bar(
        x=d[col], y=d.avg, marker_color=[BLUE if i == top else SOFT for i in d.index],
        text=[f'{v:,.0f}' if i == top else '' for i, v in zip(d.index, d.avg)],
        textposition='outside', cliponaxis=False, customdata=d.days,
        hovertemplate='%{x}<br>%{y:,.0f} rentals/day · %{customdata} days<extra></extra>'))
    fig.update_layout(barcornerradius=8, bargap=0.3)
    fig.update_yaxes(visible=False, range=[0, d.avg.max() * 1.18])
    fig.update_xaxes(showgrid=False, linecolor=LINE)
    return base(fig, h)


# ---------------------------------------------------------------------
# HEADER
# ---------------------------------------------------------------------
st.markdown('<h1 class="title">Bike Sharing Dashboard</h1>'
            '<p class="sub">Daily bike rentals in Washington D.C., 2011–2012</p><div class="road"></div>',
            unsafe_allow_html=True)

# ---------------------------------------------------------------------
# 1. DAILY RENTS
# ---------------------------------------------------------------------
section('Daily Rents')
total, avg_day = df.cnt.sum(), df.cnt.mean()
reg, cas = df.registered.sum(), df.casual.sum()

with card('summary'):
    m = st.columns(4)
    m[0].markdown(metric('Total rents', f'{total:,.0f}', delta(total, prev.cnt.sum() if prev is not None else None)),
                  unsafe_allow_html=True)
    m[1].markdown(metric('Avg daily rents', f'{avg_day:,.0f}', delta(avg_day, prev.cnt.mean() if prev is not None else None)),
                  unsafe_allow_html=True)
    m[2].markdown(metric('Registered', f'{reg:,.0f}', f'<div class="d flat">{reg / total:.0%} of total</div>', 'blue'),
                  unsafe_allow_html=True)
    m[3].markdown(metric('Casual', f'{cas:,.0f}', f'<div class="d flat">{cas / total:.0%} of total</div>', 'orange'),
                  unsafe_allow_html=True)

    t = df.sort_values('dteday')
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t.dteday, y=t.cnt, name='Daily', mode='lines', line=dict(color=SOFT, width=1.3),
                             hovertemplate='%{x|%d %b %Y}<br>%{y:,.0f} rentals<extra></extra>'))
    fig.add_trace(go.Scatter(x=t.dteday, y=t.cnt.rolling(7, min_periods=1).mean(), name='7-day average',
                             mode='lines', line=dict(color=BLUE, width=3, shape='spline'),
                             fill='tozeroy', fillcolor='rgba(37,99,235,.08)',
                             hovertemplate='%{x|%d %b %Y}<br>7-day avg: %{y:,.0f}<extra></extra>'))
    fig.update_xaxes(showgrid=False, linecolor=LINE)
    fig.update_yaxes(gridcolor='#EEF1F6', zeroline=False)
    show(legend_top(base(fig, 330)))

# ---------------------------------------------------------------------
# 2. USER ANALYSIS
# ---------------------------------------------------------------------
section('User Analysis')
c1, c2 = st.columns([3, 2], gap='medium')

with c1, card('workday'):
    head('Rentals by day type', 'avg per day')
    g = df.groupby('daytype')[['registered', 'casual']].mean().reindex([WD, WE])
    fig = go.Figure()
    for name, color in [('registered', BLUE), ('casual', ORANGE)]:
        fig.add_trace(go.Bar(x=g.index, y=g[name], name=name.capitalize(), marker_color=color,
                             texttemplate='%{y:,.0f}', textposition='outside', cliponaxis=False,
                             hovertemplate='%{x}<br>%{fullData.name}: %{y:,.0f}<extra></extra>'))
    fig.update_layout(barmode='group', barcornerradius=8, bargap=0.35, bargroupgap=0.08)
    fig.update_yaxes(visible=False, range=[0, g.values.max() * 1.18])
    fig.update_xaxes(showgrid=False, linecolor=LINE)
    show(legend_top(base(fig, 340)))

with c2, card('mix'):
    head('Casual vs registered', 'share of total')
    fig = go.Figure(go.Pie(labels=['Registered', 'Casual'], values=[reg, cas], hole=0.68, sort=False,
                           marker=dict(colors=[BLUE, ORANGE], line=dict(color='white', width=3)),
                           textinfo='percent', textfont=dict(size=14, color='white'),
                           hovertemplate='%{label}: %{value:,.0f}<extra></extra>'))
    fig.add_annotation(text=f'<b>{total:,.0f}</b><br><span style="color:{MUTED};font-size:12px">rentals</span>',
                       showarrow=False, font=dict(size=20))
    show(legend_top(base(fig, 340)))

# ---------------------------------------------------------------------
# 3. TIME BASED PATTERN
# ---------------------------------------------------------------------
section('Time Based Pattern')
c1, c2 = st.columns([2, 3], gap='medium')
with c1, card('season'):
    head('By season', 'avg per day')
    show(bars('season_name', list(SEASONS.values())))
with c2, card('month'):
    head('By month', 'avg per day')
    show(bars('month_name', MONTHS))

# ---------------------------------------------------------------------
# 4. ENVIRONMENTAL FACTORS
# ---------------------------------------------------------------------
section('Environmental Factors')
env = [('cat_temp', 'Temperature', ['very low', 'low', 'medium', 'high', 'very high']),
       ('cat_hum', 'Humidity', ['low', 'medium', 'high']),
       ('cat_wind', 'Wind speed', ['low', 'medium', 'high']),
       ('weather_name', 'Weather', list(WEATHER.values()))]
for row in (env[:2], env[2:]):
    for col, (name, title, order) in zip(st.columns(2, gap='medium'), row):
        with col, card(name):
            head(title, 'avg per day')
            show(bars(name, order, 280))

st.caption(f'{len(df):,} days · {start:%d %b %Y} – {end:%d %b %Y} · '
           'Blue bar = highest. Hover a bar to see how many days it is based on.')
