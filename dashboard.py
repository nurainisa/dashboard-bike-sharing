# =====================================================================
# Bike Sharing Analytics Dashboard
# Dataset : Capital Bikeshare (Washington D.C.), harian 2011-2012
# Stack   : Streamlit + Plotly + Pandas
# =====================================================================
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title='Bike Sharing Analytics',
    page_icon='🚲',
    layout='wide',
    initial_sidebar_state='expanded',
)

# ---------------------------------------------------------------------
# 1. DESIGN TOKENS
# ---------------------------------------------------------------------
INK = '#10252E'        # teks utama
MUTED = '#5E727A'      # teks sekunder
PRIMARY = '#0B6E75'    # teal -> registered / highlight utama
ACCENT = '#E8871E'     # oranye -> casual
NEUTRAL = '#C5D1D4'    # bar non-highlight
GRID = '#E3EAEC'
BG = '#F5F8F8'
FONT = 'Source Sans 3, sans-serif'

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&family=Source+Sans+3:wght@400;600&display=swap');

html, body, [class*="css"], .stApp {{ font-family: {FONT}; color: {INK}; }}
.stApp {{ background: {BG}; }}
#MainMenu, footer, header[data-testid="stHeader"] {{ visibility: hidden; height: 0; }}
.block-container {{ padding-top: 2rem; padding-bottom: 3rem; max-width: 1280px; }}

h1.title {{
    font-family: 'Bricolage Grotesque', sans-serif; font-weight: 700;
    font-size: 2.5rem; line-height: 1.1; margin: 0 0 .4rem 0; color: {INK};
}}
p.lede {{ color: {MUTED}; font-size: 1.08rem; max-width: 62ch; margin: 0 0 1.6rem 0; }}

.section-title {{
    font-family: 'Bricolage Grotesque', sans-serif; font-weight: 700;
    font-size: 1.35rem; margin: 2.2rem 0 .2rem 0;
}}
.section-sub {{ color: {MUTED}; margin: 0 0 .8rem 0; font-size: .98rem; }}
.chart-title {{ font-weight: 600; font-size: 1.02rem; margin: .6rem 0 0 0; }}
.chart-sub {{ color: {MUTED}; font-size: .88rem; margin: 0 0 .2rem 0; }}

/* KPI */
.kpi {{
    background: #fff; border: 1px solid {GRID}; border-radius: 10px;
    padding: 1rem 1.2rem; height: 100%;
}}
.kpi .label {{ color: {MUTED}; font-size: .92rem; }}
.kpi .value {{
    font-family: 'Bricolage Grotesque', sans-serif; font-weight: 700;
    font-size: 2rem; line-height: 1.15; margin: .15rem 0;
}}
.kpi .delta {{ font-size: .88rem; font-weight: 600; }}
.kpi .delta.pos {{ color: #1B7F4B; }}
.kpi .delta.neg {{ color: #B3382C; }}
.kpi .delta.flat {{ color: {MUTED}; font-weight: 400; }}

/* Insight */
.insight {{
    background: #fff; border-left: 4px solid {PRIMARY};
    padding: .85rem 1.1rem; border-radius: 0 10px 10px 0; height: 100%;
}}
.insight.accent {{ border-left-color: {ACCENT}; }}
.insight b {{ display: block; font-size: .95rem; margin-bottom: .25rem; }}
.insight span {{ color: {MUTED}; font-size: .93rem; line-height: 1.45; display: block; }}

/* Tabs */
button[data-baseweb="tab"] {{ font-size: 1rem; font-weight: 600; }}
div[data-baseweb="tab-highlight"] {{ background-color: {PRIMARY}; }}

/* Sidebar */
section[data-testid="stSidebar"] {{ background: #fff; border-right: 1px solid {GRID}; }}

.footnote {{ color: {MUTED}; font-size: .85rem; margin-top: 2.5rem;
             border-top: 1px solid {GRID}; padding-top: 1rem; }}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------
# 2. LABEL & URUTAN KATEGORI
# ---------------------------------------------------------------------
SEASON_MAP = {1: 'Spring', 2: 'Summer', 3: 'Fall', 4: 'Winter'}
WEATHER_MAP = {1: 'Clear', 2: 'Mist / cloudy', 3: 'Light rain / snow', 4: 'Heavy rain / snow'}
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
WEEKDAY_MAP = {0: 'Sun', 1: 'Mon', 2: 'Tue', 3: 'Wed', 4: 'Thu', 5: 'Fri', 6: 'Sat'}
WD, WE = 'Working day', 'Weekend / holiday'

SEASON_ORDER = list(SEASON_MAP.values())
WEATHER_ORDER = list(WEATHER_MAP.values())
LEVEL3 = ['low', 'medium', 'high']
TEMP_ORDER = ['very low', 'low', 'medium', 'high', 'very high']
USER_COLORS = {'Registered': PRIMARY, 'Casual': ACCENT}


# ---------------------------------------------------------------------
# 3. LOAD & PREPARE DATA
# ---------------------------------------------------------------------
@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(Path(__file__).parent / 'day_df.csv')
    df['dteday'] = pd.to_datetime(df['dteday'])
    df['year'] = df['dteday'].dt.year
    df['season_name'] = df['season'].map(SEASON_MAP)
    df['weather_name'] = df['weathersit'].map(WEATHER_MAP)
    df['month_name'] = pd.Categorical(df['mnth'].map(dict(enumerate(MONTHS, 1))),
                                      categories=MONTHS, ordered=True)
    df['day_name'] = pd.Categorical(df['weekday'].map(WEEKDAY_MAP),
                                    categories=DAYS, ordered=True)
    df['daytype'] = np.where(df['workingday'] == 1, WD, WE)
    # kolom temp pada dataset ternormalisasi (dibagi 41 °C)
    df['temp_c'] = df['temp'] * 41
    return df


def apply_filters(df, start, end, seasons, daytypes):
    return df[
        df['dteday'].between(start, end)
        & df['season_name'].isin(seasons)
        & df['daytype'].isin(daytypes)
    ]


all_df = load_data()
min_date, max_date = all_df['dteday'].min().date(), all_df['dteday'].max().date()

# ---------------------------------------------------------------------
# 4. SIDEBAR FILTER
# ---------------------------------------------------------------------
with st.sidebar:
    st.markdown('### Filters')
    date_range = st.date_input(
        'Date range', value=(min_date, max_date),
        min_value=min_date, max_value=max_date,
    )
    seasons = st.multiselect('Season', SEASON_ORDER, default=SEASON_ORDER)
    daytypes = st.multiselect('Day type', [WD, WE], default=[WD, WE])
    st.caption('Charts, KPIs and insights update with every filter.')

if not (isinstance(date_range, (list, tuple)) and len(date_range) == 2):
    st.info('Pick an end date to apply the date range.')
    st.stop()

start, end = (pd.Timestamp(d) for d in date_range)
main_df = apply_filters(all_df, start, end, seasons, daytypes)

if main_df.empty:
    st.warning('No data matches the current filters. Try widening the selection.')
    st.stop()

# periode pembanding: rentang waktu yang sama panjangnya tepat sebelum periode terpilih
n_days = (end - start).days + 1
prev_start, prev_end = start - pd.Timedelta(days=n_days), start - pd.Timedelta(days=1)
prev_df = None
if prev_start.date() >= min_date:
    prev_df = apply_filters(all_df, prev_start, prev_end, seasons, daytypes)
    if prev_df.empty:
        prev_df = None


# ---------------------------------------------------------------------
# 5. HELPER
# ---------------------------------------------------------------------
def kpi(label, value, delta_html):
    return (f'<div class="kpi"><div class="label">{label}</div>'
            f'<div class="value">{value}</div>{delta_html}</div>')


def delta_pct(cur, prev, suffix='vs previous period'):
    if prev is None or prev == 0:
        return '<div class="delta flat">No earlier period to compare</div>'
    ch = (cur / prev - 1) * 100
    cls = 'pos' if ch >= 0 else 'neg'
    arrow = '▲' if ch >= 0 else '▼'
    return f'<div class="delta {cls}">{arrow} {abs(ch):.1f}% <span style="font-weight:400;color:{MUTED}">{suffix}</span></div>'


def delta_pp(cur, prev):
    if prev is None:
        return '<div class="delta flat">No earlier period to compare</div>'
    ch = cur - prev
    cls = 'pos' if ch >= 0 else 'neg'
    arrow = '▲' if ch >= 0 else '▼'
    return f'<div class="delta {cls}">{arrow} {abs(ch):.1f} pp <span style="font-weight:400;color:{MUTED}">vs previous period</span></div>'


def section(title, sub):
    st.markdown(f'<div class="section-title">{title}</div><div class="section-sub">{sub}</div>',
                unsafe_allow_html=True)


def chart_head(title, sub=''):
    st.markdown(f'<div class="chart-title">{title}</div><div class="chart-sub">{sub}</div>',
                unsafe_allow_html=True)


def style(fig, height=340, legend=False):
    fig.update_layout(
        height=height, margin=dict(l=4, r=4, t=14, b=4),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family=FONT, color=INK, size=13),
        showlegend=legend,
        legend=dict(orientation='h', y=1.12, x=0, title=None),
        hoverlabel=dict(bgcolor='white', font_family=FONT),
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID, title=None)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, title=None)
    return fig


def show(fig):
    st.plotly_chart(fig, width='stretch', config={'displayModeBar': False})


def avg_by(df, col, order=None):
    """Rata-rata sewa per hari per kategori (adil walau jumlah harinya beda)."""
    g = df.groupby(col, observed=True).cnt.agg(avg='mean', days='count').reset_index()
    if order:
        g[col] = pd.Categorical(g[col], categories=order, ordered=True)
        g = g.sort_values(col)
    g[col] = g[col].astype(str)
    return g.reset_index(drop=True)


def bar(data, x, height=300):
    """Bar chart dengan bar tertinggi di-highlight."""
    top = data['avg'].idxmax()
    colors = [PRIMARY if i == top else NEUTRAL for i in data.index]
    fig = go.Figure(go.Bar(
        x=data[x], y=data['avg'], marker_color=colors,
        text=data['avg'], texttemplate='%{text:,.0f}', textposition='outside',
        customdata=data['days'], cliponaxis=False,
        hovertemplate='%{x}<br>Avg daily rents: %{y:,.0f}<br>Based on %{customdata} days<extra></extra>',
    ))
    fig.update_yaxes(visible=False, range=[0, data['avg'].max() * 1.18])
    return style(fig, height)


# ---------------------------------------------------------------------
# 6. HEADER
# ---------------------------------------------------------------------
st.markdown('<h1 class="title">Bike Sharing Analytics 🚲</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="lede">What drives daily bike rentals in Washington D.C.? '
    'An exploration of 731 days (2011–2012) covering seasons, weather, '
    'and the difference between casual riders and registered members.</p>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------
# 7. KPI
# ---------------------------------------------------------------------
total = main_df.cnt.sum()
avg_daily = main_df.cnt.mean()
reg_share = main_df.registered.sum() / total * 100
peak = main_df.loc[main_df.cnt.idxmax()]

if prev_df is not None:
    p_total, p_avg = prev_df.cnt.sum(), prev_df.cnt.mean()
    p_share = prev_df.registered.sum() / prev_df.cnt.sum() * 100
else:
    p_total = p_avg = p_share = None

k1, k2, k3, k4 = st.columns(4)
k1.markdown(kpi('Total rentals', f'{total:,.0f}', delta_pct(total, p_total)), unsafe_allow_html=True)
k2.markdown(kpi('Average per day', f'{avg_daily:,.0f}', delta_pct(avg_daily, p_avg)), unsafe_allow_html=True)
k3.markdown(kpi('Registered share', f'{reg_share:.1f}%', delta_pp(reg_share, p_share)), unsafe_allow_html=True)
k4.markdown(kpi('Busiest day', f'{peak.cnt:,.0f}',
                f'<div class="delta flat">{peak.dteday:%d %b %Y} · {peak.weather_name.lower()}</div>'),
            unsafe_allow_html=True)


# ---------------------------------------------------------------------
# 8. KEY INSIGHTS (dihitung otomatis dari data terfilter)
# ---------------------------------------------------------------------
def build_insights(df):
    cards = []

    s = df.groupby('season_name').cnt.mean()
    m = df.groupby('month_name', observed=True).cnt.mean().dropna()
    if len(s) > 1:
        cards.append(('Seasonality', f'{s.idxmax()} is the strongest season at {s.max():,.0f} rentals a day, '
                      f'{(s.max() / s.min() - 1) * 100:.0f}% above {s.idxmin()}. '
                      f'{m.idxmax()} is the peak month.', False))

    d = df.groupby('daytype')[['casual', 'registered']].mean()
    if {WD, WE} <= set(d.index):
        cas = (d.loc[WE, 'casual'] / d.loc[WD, 'casual'] - 1) * 100
        reg = (d.loc[WD, 'registered'] / d.loc[WE, 'registered'] - 1) * 100
        cards.append(('Commuters vs leisure riders',
                      f'Registered members ride {abs(reg):.0f}% {"more" if reg >= 0 else "less"} on working days, '
                      f'while casual riders ride {abs(cas):.0f}% {"more" if cas >= 0 else "less"} on weekends and holidays.', True))

    w = df.groupby('weather_name').cnt.agg(['mean', 'count'])
    if 'Clear' in w.index and len(w) > 1:
        worst = w.drop('Clear')['mean'].idxmin()
        drop = (1 - w.loc[worst, 'mean'] / w.loc['Clear', 'mean']) * 100
        cards.append(('Weather sensitivity',
                      f'{worst} days see {drop:.0f}% fewer rentals than clear days '
                      f'(based on {int(w.loc[worst, "count"])} days).', False))

    if df.temp_c.nunique() > 2:
        r = df[['temp_c', 'cnt']].corr().iloc[0, 1]
        cards.append(('Temperature effect',
                      f'Temperature and daily rentals have a correlation of {r:.2f}: '
                      f'rentals rise steadily as it gets warmer.' if r > 0.3 else
                      f'Temperature and daily rentals have a correlation of {r:.2f}.', True))
    return cards


section('Key insights', 'The main takeaways for the selected period and filters.')
cards = build_insights(main_df)
for col, (title, text, accent) in zip(st.columns(len(cards)), cards):
    col.markdown(f'<div class="insight {"accent" if accent else ""}"><b>{title}</b><span>{text}</span></div>',
                 unsafe_allow_html=True)

# ---------------------------------------------------------------------
# 9. TAB ANALISIS
# ---------------------------------------------------------------------
section('Explore the data', 'Switch between tabs to look at demand from different angles.')
tab_trend, tab_user, tab_season, tab_env = st.tabs(
    ['Demand trend', 'Rider types', 'Seasonal pattern', 'Weather & environment'])

# ---- TAB 1: TREND ---------------------------------------------------
with tab_trend:
    chart_head('Daily rentals', 'Thin line = daily value, thick line = 7-day moving average')
    daily = main_df.sort_values('dteday').copy()
    daily['ma7'] = daily['cnt'].rolling(7, min_periods=1).mean()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=daily.dteday, y=daily.cnt, name='Daily', mode='lines',
                             line=dict(color=NEUTRAL, width=1.2),
                             hovertemplate='%{x|%d %b %Y}<br>%{y:,.0f} rentals<extra></extra>'))
    fig.add_trace(go.Scatter(x=daily.dteday, y=daily.ma7, name='7-day average', mode='lines',
                             line=dict(color=PRIMARY, width=3),
                             hovertemplate='%{x|%d %b %Y}<br>7-day avg: %{y:,.0f}<extra></extra>'))
    style(fig, 380, legend=True)
    show(fig)

    chart_head('Monthly rentals: 2011 vs 2012', 'Year-over-year growth is visible across almost every month')
    monthly = (main_df.groupby(['year', 'month_name'], observed=True).cnt.sum()
               .reset_index().dropna())
    monthly['year'] = monthly['year'].astype(str)
    fig = px.line(monthly, x='month_name', y='cnt', color='year', markers=True,
                  category_orders={'month_name': MONTHS},
                  color_discrete_map={'2011': ACCENT, '2012': PRIMARY})
    fig.update_traces(line_width=3, marker_size=8,
                      hovertemplate='%{x} %{fullData.name}<br>%{y:,.0f} rentals<extra></extra>')
    style(fig, 340, legend=True)
    show(fig)

# ---- TAB 2: USER ----------------------------------------------------
with tab_user:
    c1, c2 = st.columns([3, 2])
    with c1:
        chart_head('Average rentals by day of week', 'Registered members dominate weekdays, casual riders peak on weekends')
        wk = (main_df.groupby('day_name', observed=True)[['registered', 'casual']].mean()
              .reset_index().melt(id_vars='day_name', var_name='type', value_name='avg'))
        wk['type'] = wk['type'].str.capitalize()
        fig = px.bar(wk, x='day_name', y='avg', color='type', barmode='stack',
                     category_orders={'day_name': DAYS, 'type': ['Registered', 'Casual']},
                     color_discrete_map=USER_COLORS)
        fig.update_traces(hovertemplate='%{x}<br>%{fullData.name}: %{y:,.0f}<extra></extra>')
        style(fig, 360, legend=True)
        show(fig)
    with c2:
        chart_head('Share of total rentals', 'Registered vs casual riders')
        reg_total, cas_total = main_df.registered.sum(), main_df.casual.sum()
        fig = go.Figure(go.Pie(
            labels=['Registered', 'Casual'], values=[reg_total, cas_total], hole=0.62,
            marker=dict(colors=[PRIMARY, ACCENT]), sort=False, textinfo='percent',
            textfont=dict(size=15, color='white'),
            hovertemplate='%{label}: %{value:,.0f}<extra></extra>',
        ))
        fig.add_annotation(text=f'<b>{total:,.0f}</b><br>rentals', showarrow=False,
                           font=dict(size=16, color=INK))
        style(fig, 360, legend=True)
        show(fig)

    chart_head('Working days vs weekends / holidays', 'Average rentals per day by rider type')
    dt = (main_df.groupby('daytype')[['registered', 'casual']].mean().reset_index()
          .melt(id_vars='daytype', var_name='type', value_name='avg'))
    dt['type'] = dt['type'].str.capitalize()
    fig = px.bar(dt, x='daytype', y='avg', color='type', barmode='group', text_auto=',.0f',
                 category_orders={'daytype': [WD, WE], 'type': ['Registered', 'Casual']},
                 color_discrete_map=USER_COLORS)
    fig.update_traces(textposition='outside', cliponaxis=False)
    fig.update_yaxes(visible=False)
    style(fig, 320, legend=True)
    show(fig)

# ---- TAB 3: SEASONAL ------------------------------------------------
with tab_season:
    c1, c2 = st.columns([2, 3])
    with c1:
        chart_head('By season', 'Average rentals per day')
        show(bar(avg_by(main_df, 'season_name', SEASON_ORDER), 'season_name', 340))
    with c2:
        chart_head('By month', 'Average rentals per day')
        show(bar(avg_by(main_df, 'month_name', MONTHS), 'month_name', 340))
    st.caption('Averages per day are used instead of totals, so categories with more recorded days are not unfairly favoured.')

# ---- TAB 4: ENVIRONMENT --------------------------------------------
with tab_env:
    chart_head('Temperature vs daily rentals', 'Each dot is one day. The line shows the overall trend.')
    fig = px.scatter(main_df, x='temp_c', y='cnt', color='season_name', opacity=0.7,
                     category_orders={'season_name': SEASON_ORDER},
                     color_discrete_map={'Spring': '#7FB77E', 'Summer': ACCENT,
                                         'Fall': '#9C6B4E', 'Winter': '#5B8DB8'},
                     custom_data=['dteday'])
    fig.update_traces(marker_size=7, hovertemplate='%{customdata[0]|%d %b %Y}<br>%{x:.1f} °C · %{y:,.0f} rentals<extra></extra>')
    if main_df.temp_c.nunique() > 2:
        coef = np.polyfit(main_df.temp_c, main_df.cnt, 1)
        xs = np.linspace(main_df.temp_c.min(), main_df.temp_c.max(), 50)
        fig.add_trace(go.Scatter(x=xs, y=np.polyval(coef, xs), mode='lines', name='Trend',
                                 line=dict(color=INK, width=2.5, dash='dash'), hoverinfo='skip'))
    fig.update_xaxes(title='Temperature (°C)')
    style(fig, 380, legend=True)
    show(fig)

    st.markdown('<div class="chart-sub" style="margin-top:.6rem">Average rentals per day by condition. '
                'Hover a bar to see how many days it is based on.</div>', unsafe_allow_html=True)
    e1, e2 = st.columns(2)
    with e1:
        chart_head('Temperature level')
        show(bar(avg_by(main_df, 'cat_temp', TEMP_ORDER), 'cat_temp'))
    with e2:
        chart_head('Weather condition')
        show(bar(avg_by(main_df, 'weather_name', WEATHER_ORDER), 'weather_name'))
    e3, e4 = st.columns(2)
    with e3:
        chart_head('Humidity level')
        show(bar(avg_by(main_df, 'cat_hum', LEVEL3), 'cat_hum'))
    with e4:
        chart_head('Wind speed level')
        show(bar(avg_by(main_df, 'cat_wind', LEVEL3), 'cat_wind'))
    st.caption('Rainy and snowy days are rare in this dataset, so treat that bar as indicative rather than conclusive.')

# ---------------------------------------------------------------------
# 10. FOOTER
# ---------------------------------------------------------------------
st.markdown(
    f'<div class="footnote">Showing {len(main_df):,} days from {start:%d %b %Y} to {end:%d %b %Y}. '
    'Data: Capital Bikeshare daily rentals, Washington D.C., 2011–2012. '
    'Built with Streamlit, Plotly and Pandas.</div>',
    unsafe_allow_html=True,
)
