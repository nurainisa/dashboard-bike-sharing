# =====================================================================
# Bike Sharing Dashboard
# Dataset : Capital Bikeshare (Washington D.C.), harian 2011-2012
# =====================================================================
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title='Bikeshare Dashboard', page_icon='🚲', layout='wide')

# ---------------------------------------------------------------------
# DESIGN TOKENS
# ---------------------------------------------------------------------
DARK, MID, LIGHT = '#0E4A36', '#2F8F63', '#CFE5D8'
BG, INK, MUTED = '#EDF2EF', '#12261D', '#7A8C83'
FONT = 'Plus Jakarta Sans, sans-serif'

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;700;800&display=swap');
html, body, .stApp, [class*="css"] {{ font-family: {FONT}; color: {INK}; }}
.stApp {{ background: {BG}; }}
[data-testid="stToolbar"], #MainMenu, footer {{ visibility: hidden; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 1.5rem; max-width: 1320px; }}
section[data-testid="stSidebar"] {{ background: #fff; }}

h1.title {{ font-weight: 800; font-size: 2.6rem; margin: 0; letter-spacing: -.02em; }}
p.sub {{ color: {MUTED}; margin: 0 0 1.2rem 0; }}

/* kartu grafik */
div[class*="st-key-card_"] {{
    background: #fff; border: none; border-radius: 26px; padding: 1rem 1.2rem .4rem;
}}
.ct {{ font-weight: 700; font-size: 1.05rem; }}
.ct span {{ color: {MUTED}; font-weight: 500; font-size: .82rem; margin-left: .5rem; }}

/* kartu KPI */
.kpi {{ background: #fff; border-radius: 26px; padding: 1.1rem 1.3rem; height: 100%; min-height: 150px; }}
.kpi.dark {{ background: linear-gradient(145deg, {MID} 0%, {DARK} 100%); color: #fff; }}
.kpi .l {{ font-weight: 600; font-size: .98rem; opacity: .9; }}
.kpi .v {{ font-weight: 800; font-size: 2.7rem; line-height: 1.1; margin: .35rem 0 .5rem; letter-spacing: -.02em; }}
.pill {{ display: inline-block; border-radius: 99px; padding: .15rem .65rem; font-size: .78rem; font-weight: 700;
         background: {LIGHT}; color: {DARK}; }}
.pill.down {{ background: #F8DAD5; color: #A3342A; }}
.kpi.dark .pill {{ background: rgba(255,255,255,.2); color: #fff; }}
.kpi .n {{ font-size: .8rem; opacity: .75; margin-left: .4rem; }}
.legend {{ text-align: center; font-size: .85rem; color: {MUTED}; margin-top: -.6rem; }}
.legend i {{ display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin: 0 .3rem 0 .8rem; }}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------
# DATA
# ---------------------------------------------------------------------
SEASONS = {1: 'Spring', 2: 'Summer', 3: 'Fall', 4: 'Winter'}
WEATHER = {1: 'Clear', 2: 'Mist', 3: 'Rain / snow', 4: 'Heavy rain'}
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
WEEKDAY = {0: 'Sun', 1: 'Mon', 2: 'Tue', 3: 'Wed', 4: 'Thu', 5: 'Fri', 6: 'Sat'}


@st.cache_data
def load_data():
    df = pd.read_csv(Path(__file__).parent / 'day_df.csv', parse_dates=['dteday'])
    df['season_name'] = df['season'].map(SEASONS)
    df['weather_name'] = df['weathersit'].map(WEATHER)
    df['month_name'] = df['mnth'].map(dict(enumerate(MONTHS, 1)))
    df['day_name'] = df['weekday'].map(WEEKDAY)
    return df


all_df = load_data()
dmin, dmax = all_df.dteday.min().date(), all_df.dteday.max().date()

with st.sidebar:
    st.markdown('### 🚲 Bikeshare')
    rng = st.date_input('Date range', value=(dmin, dmax), min_value=dmin, max_value=dmax)
    seasons = st.multiselect('Season', list(SEASONS.values()), default=list(SEASONS.values()))

if not (isinstance(rng, (list, tuple)) and len(rng) == 2):
    st.info('Pick an end date.')
    st.stop()

start, end = pd.Timestamp(rng[0]), pd.Timestamp(rng[1])


def subset(a, b):
    return all_df[all_df.dteday.between(a, b) & all_df.season_name.isin(seasons)]


df = subset(start, end)
if df.empty:
    st.warning('No data for this filter.')
    st.stop()

# periode pembanding (panjang sama, tepat sebelum periode terpilih)
n = (end - start).days + 1
prev = subset(start - pd.Timedelta(days=n), start - pd.Timedelta(days=1)) \
    if (start - pd.Timedelta(days=n)).date() >= dmin else pd.DataFrame()

# ---------------------------------------------------------------------
# HELPER
# ---------------------------------------------------------------------
def card(name):
    return st.container(border=True, key=f'card_{name}')


def head(title, sub=''):
    st.markdown(f'<div class="ct">{title}<span>{sub}</span></div>', unsafe_allow_html=True)


def show(fig):
    st.plotly_chart(fig, width='stretch', config={'displayModeBar': False})


def base(fig, h):
    fig.update_layout(height=h, margin=dict(l=0, r=0, t=10, b=0), showlegend=False,
                      paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                      font=dict(family=FONT, color=INK, size=13),
                      hoverlabel=dict(bgcolor='white', font_family=FONT))
    return fig


def avg_by(col, order):
    g = df.groupby(col).cnt.agg(avg='mean', days='count').reindex(order).dropna().reset_index()
    return g.rename(columns={'index': col})


def pills(col, order, h=260, horizontal=False):
    """Bar bulat: tertinggi hijau tua, terendah bergaris (seperti referensi)."""
    d = avg_by(col, order)
    top, low = d.avg.idxmax(), d.avg.idxmin()
    hatch = [i == low and len(d) > 2 for i in d.index]
    colors = [DARK if i == top else MID for i in d.index]
    marker = dict(color=colors, pattern=dict(
        shape=['/' if x else '' for x in hatch],
        fgcolor=[MID if x else c for x, c in zip(hatch, colors)],
        bgcolor=[LIGHT if x else c for x, c in zip(hatch, colors)]))
    text = [f'{v:,.0f}' if i == top else '' for i, v in zip(d.index, d.avg)]
    kw = dict(x=d.avg, y=d[col], orientation='h') if horizontal else dict(x=d[col], y=d.avg)
    fig = go.Figure(go.Bar(**kw, marker=marker, text=text, textposition='outside', cliponaxis=False,
                           customdata=d.days,
                           hovertemplate=('%{y}<br>%{x:,.0f}' if horizontal else '%{x}<br>%{y:,.0f}')
                           + ' rentals/day · %{customdata} days<extra></extra>'))
    fig.update_layout(barcornerradius='50%', bargap=0.22)
    if horizontal:
        fig.update_yaxes(autorange='reversed', showgrid=False)
        fig.update_xaxes(visible=False, range=[0, d.avg.max() * 1.2])
    else:
        fig.update_yaxes(visible=False, range=[0, d.avg.max() * 1.2])
        fig.update_xaxes(showgrid=False)
    return base(fig, h)


def kpi(label, value, note, dark=False):
    return f'<div class="kpi {"dark" if dark else ""}"><div class="l">{label}</div><div class="v">{value}</div>{note}</div>'


def change(cur, old):
    if old is None or old == 0:
        return '<span class="pill">first period</span>'
    c = (cur / old - 1) * 100
    return (f'<span class="pill {"" if c >= 0 else "down"}">{"▲" if c >= 0 else "▼"} {abs(c):.1f}%</span>'
            '<span class="n">vs prior period</span>')


# ---------------------------------------------------------------------
# HEADER + KPI
# ---------------------------------------------------------------------
st.markdown('<h1 class="title">Dashboard</h1><p class="sub">Bike rentals in Washington D.C., 2011–2012</p>',
            unsafe_allow_html=True)

total, avg_day = df.cnt.sum(), df.cnt.mean()
reg_share = df.registered.sum() / total * 100
peak = df.loc[df.cnt.idxmax()]
has_prev = not prev.empty
p_share = prev.registered.sum() / prev.cnt.sum() * 100 if has_prev else None

k = st.columns(4, gap='small')
k[0].markdown(kpi('Total rentals', f'{total:,.0f}', change(total, prev.cnt.sum() if has_prev else None), True),
              unsafe_allow_html=True)
k[1].markdown(kpi('Avg per day', f'{avg_day:,.0f}', change(avg_day, prev.cnt.mean() if has_prev else None)),
              unsafe_allow_html=True)
k[2].markdown(kpi('Registered', f'{reg_share:.0f}%',
                  f'<span class="pill">{"▲" if has_prev and reg_share >= p_share else "▼"} '
                  f'{abs(reg_share - p_share):.1f} pp</span><span class="n">vs prior period</span>'
                  if has_prev else '<span class="pill">first period</span>'), unsafe_allow_html=True)
k[3].markdown(kpi('Busiest day', f'{peak.cnt:,.0f}',
                  f'<span class="pill">{peak.dteday:%d %b %Y}</span>'), unsafe_allow_html=True)

st.write('')

# ---------------------------------------------------------------------
# BARIS 1: pola mingguan | registered vs casual | musim
# ---------------------------------------------------------------------
c1, c2, c3 = st.columns([5, 3, 4], gap='small')
with c1, card('week'):
    head('Weekly pattern', 'avg rentals / day')
    show(pills('day_name', DAYS, 270))

with c2, card('gauge'):
    head('Rider mix')
    g = go.Figure(go.Indicator(
        mode='gauge+number', value=reg_share, number=dict(suffix='%', font=dict(size=42, family=FONT)),
        gauge=dict(axis=dict(range=[0, 100], visible=False), shape='angular',
                   bar=dict(color=MID, thickness=1), bgcolor=LIGHT, borderwidth=0)))
    show(base(g, 230))
    st.markdown(f'<div class="legend"><i style="background:{MID}"></i>Registered'
                f'<i style="background:{LIGHT}"></i>Casual</div>', unsafe_allow_html=True)

with c3, card('season'):
    head('Season', 'avg rentals / day')
    show(pills('season_name', list(SEASONS.values()), 270))

# ---------------------------------------------------------------------
# BARIS 2: tren harian | cuaca
# ---------------------------------------------------------------------
c1, c2 = st.columns([8, 4], gap='small')
with c1, card('trend'):
    head('Daily trend', '7-day average')
    t = df.sort_values('dteday')
    fig = go.Figure(go.Scatter(
        x=t.dteday, y=t.cnt.rolling(7, min_periods=1).mean(), mode='lines',
        line=dict(color=MID, width=3, shape='spline'), fill='tozeroy', fillcolor='rgba(47,143,99,.15)',
        hovertemplate='%{x|%d %b %Y}<br>%{y:,.0f} rentals<extra></extra>'))
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor='#EEF2F0', zeroline=False)
    show(base(fig, 290))

with c2, card('weather'):
    head('Weather', 'avg rentals / day')
    show(pills('weather_name', list(WEATHER.values()), 290, horizontal=True))

# ---------------------------------------------------------------------
# BARIS 3: bulan
# ---------------------------------------------------------------------
with card('month'):
    head('Monthly pattern', 'avg rentals / day')
    show(pills('month_name', MONTHS, 260))

# ---------------------------------------------------------------------
# BARIS 4: suhu | kelembaban | angin
# ---------------------------------------------------------------------
e = st.columns(3, gap='small')
for col, (name, title, order) in zip(e, [
        ('cat_temp', 'Temperature', ['very low', 'low', 'medium', 'high', 'very high']),
        ('cat_hum', 'Humidity', ['low', 'medium', 'high']),
        ('cat_wind', 'Wind speed', ['low', 'medium', 'high'])]):
    with col, card(name):
        head(title, 'avg rentals / day')
        show(pills(name, order, 240))

st.caption(f'{len(df):,} days · {start:%d %b %Y} to {end:%d %b %Y} · '
           'Hatched bar = lowest, dark bar = highest. Hover for details.')
