"""Integrated Project - descriptive analysis of global-data-on-sustainable-energy.csv
Reproduces every number in the report (cross-check of the Excel workbook) and draws Figures 1-6.
Usage:  python analysis_and_figures.py data/global-data-on-sustainable-energy.csv
Outputs go to ./output (results.json, cleaned CSVs, PNG figures)."""
import sys, json, os
import pandas as pd, numpy as np

# Work from the script's own folder, so the CSV and the output folder are found
# wherever the script is launched from (for example VS Code's Run button).
SRC = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else 'data/global-data-on-sustainable-energy.csv'
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('output', exist_ok=True)
raw = pd.read_csv(SRC)
REN = {'Entity':'country','Year':'year',
 'Access to electricity (% of population)':'elec_access',
 'Access to clean fuels for cooking':'clean_cooking',
 'Renewable energy share in the total final energy consumption (%)':'ren_share',
 'Primary energy consumption per capita (kWh/person)':'energy_pc',
 'gdp_per_capita':'gdp_pc','Value_co2_emissions_kt_by_country':'co2_kt',
 'Low-carbon electricity (% electricity)':'lowcarbon_elec',
 'Energy intensity level of primary energy (MJ/$2017 PPP GDP)':'energy_int',
 'Electricity from renewables (TWh)':'elec_ren','Electricity from fossil fuels (TWh)':'elec_fos',
 'Electricity from nuclear (TWh)':'elec_nuc'}
df = raw.rename(columns=REN)
dens_col = [c for c in df.columns if c.startswith('Density')][0]
df.loc[df.country == 'Tuvalu', 'energy_pc'] = np.nan  # 0 kWh is a placeholder, not a real value
df['density'] = pd.to_numeric(df[dens_col].str.replace(',', '', regex=False), errors='coerce')
out = {}
# ---------- data quality ----------
out['rows'], out['cols'] = raw.shape
out['countries'] = int(df.country.nunique())
out['years'] = [int(df.year.min()), int(df.year.max())]
out['missing_pct'] = (raw.isna().mean()*100).round(1).to_dict()
out['missing_n'] = raw.isna().sum().to_dict()
out['incomplete_countries'] = df.groupby('country').size()[lambda s: s < 21].to_dict()
out['dens_with_comma'] = int(raw[dens_col].str.contains(',', na=False).sum())
out['lowcarbon_over100'] = int((df.lowcarbon_elec > 100).sum())
m2020 = df[df.year == 2020][['ren_share','co2_kt','energy_int']].isna().mean().round(3).to_dict()
out['missing_2020'] = m2020
# ---------- 2019 cross-section ----------
y = df[df.year == 2019].copy()
out['n2019'] = len(y)
V = ['elec_access','clean_cooking','ren_share','energy_pc','gdp_pc','co2_kt']
def desc(s):
    s = s.dropna(); q1, q2, q3 = s.quantile([.25,.5,.75])  # pandas linear = Excel QUARTILE.INC
    return dict(n=int(s.size), mean=s.mean(), median=q2, sd=s.std(ddof=1), var=s.var(ddof=1),
                min=s.min(), q1=q1, q3=q3, max=s.max(), range=s.max()-s.min(), iqr=q3-q1,
                skew=s.skew(), kurt=s.kurt(), cv=s.std(ddof=1)/s.mean())
out['desc'] = {v: {k: float(x) for k, x in desc(y[v]).items()} for v in V}
out['access_eq100'] = int((y.elec_access == 100).sum())
out['access_ge995'] = int((y.elec_access >= 99.5).sum())
# empirical rule
er = {}
for v in V:
    s = y[v].dropna(); z = (s - s.mean())/s.std(ddof=1)
    er[v] = [float((z.abs() <= k).mean()*100) for k in (1,2,3)]
out['empirical_rule'] = er
# z-scores and fences
s = y[['country','energy_pc']].dropna().copy()
s['z'] = (s.energy_pc - s.energy_pc.mean())/s.energy_pc.std(ddof=1)
d = out['desc']['energy_pc']; upper = d['q3'] + 1.5*d['iqr']
out['energy_upper_fence'] = upper
out['energy_n_above_fence'] = int((s.energy_pc > upper).sum())
out['energy_n_z_gt3'] = int((s.z > 3).sum())
out['energy_top_z'] = s.nlargest(6, 'z')[['country','energy_pc','z']].round(2).values.tolist()
a = y[['country','elec_access']].copy(); a['z'] = (a.elec_access - a.elec_access.mean())/a.elec_access.std(ddof=1)
out['access_low_z'] = a.nsmallest(6, 'z')[['country','elec_access','z']].round(2).values.tolist()
out['access_n_z_lt_m2'] = int((a.z < -2).sum())
# CO2 concentration
c = y.co2_kt.dropna(); out['co2_top2_share'] = float(c.nlargest(2).sum()/c.sum()*100)
out['co2_top10_share'] = float(c.nlargest(10).sum()/c.sum()*100)
# frequency distribution of ren_share (class width 10)
bins = list(range(0, 101, 10))
fr = pd.cut(y.ren_share.dropna(), bins=bins, right=False).value_counts().sort_index()
out['freq_ren'] = [[f'{int(i.left)}-<{int(i.right)}', int(n)] for i, n in fr.items()]
fa = pd.cut(y.elec_access, bins=bins, right=False, include_lowest=True)
fa = pd.cut(y.elec_access, bins=[0,10,20,30,40,50,60,70,80,90,100.0001], right=False).value_counts().sort_index()
out['freq_access'] = [int(n) for n in fa.values]
# correlation
CV = ['elec_access','clean_cooking','ren_share','energy_pc','gdp_pc']
out['corr'] = y[CV].corr().round(2).to_dict()
# income groups: GDP-per-capita quartiles
g = y.gdp_pc.dropna(); Q1, Q2, Q3 = g.quantile([.25,.5,.75])
out['gdp_quartiles'] = [float(Q1), float(Q2), float(Q3)]
def inc(v):
    if pd.isna(v): return 'Missing'
    return 'Q1 Low' if v <= Q1 else 'Q2 Lower-middle' if v <= Q2 else 'Q3 Upper-middle' if v <= Q3 else 'Q4 High'
y['income'] = y.gdp_pc.map(inc)
def band(v):
    return 'Low (<50%)' if v < 50 else 'Partial (50-<90%)' if v < 90 else 'High (90-<99.5%)' if v < 99.5 else 'Universal (>=99.5%)'
y['access_band'] = y.elec_access.map(band)
order_i = ['Q1 Low','Q2 Lower-middle','Q3 Upper-middle','Q4 High']
order_b = ['Low (<50%)','Partial (50-<90%)','High (90-<99.5%)','Universal (>=99.5%)']
ct = pd.crosstab(y.access_band, y.income).reindex(index=order_b, columns=order_i + ['Missing']).fillna(0).astype(int)
out['contingency'] = ct.to_dict()
yy = y[y.income != 'Missing']
cond = pd.crosstab(yy.access_band, yy.income, normalize='columns').reindex(index=order_b, columns=order_i)*100
out['conditional_col_pct'] = cond.round(1).to_dict()
out['band_marginal_all'] = y.access_band.value_counts().reindex(order_b).to_dict()
# five-number summary of ren_share by income group
out['ren_by_income'] = {k: [float(x) for x in yy[yy.income == k].ren_share.dropna().quantile([0,.25,.5,.75,1])] for k in order_i}
out['ren_median_by_income'] = {k: float(yy[yy.income == k].ren_share.median()) for k in order_i}
out['income_n'] = yy.income.value_counts().reindex(order_i).to_dict()
# trends (all countries present each year, 2000-2019)
t = df[df.year <= 2019].groupby('year')
trend = pd.DataFrame({'access_mean': t.elec_access.mean(), 'access_median': t.elec_access.median(),
                      'ren_mean': t.ren_share.mean(), 'ren_median': t.ren_share.median(),
                      'cook_mean': t.clean_cooking.mean(), 'n': t.size()})
tot = t[['elec_ren','elec_fos','elec_nuc']].sum()
trend['global_ren_elec_pct'] = tot.elec_ren/(tot.elec_ren + tot.elec_fos + tot.elec_nuc)*100
out['trend'] = trend.round(2).reset_index().to_dict(orient='list')
# save cleaned 2019 for workbook + figures
y.to_csv('output/clean_2019.csv', index=False)
df.to_csv('output/panel_clean.csv', index=False)
json.dump(out, open('output/results.json', 'w'), indent=1, default=str)
print(json.dumps({k: out[k] for k in ['n2019','access_eq100','access_ge995','empirical_rule','energy_upper_fence','energy_n_above_fence','energy_n_z_gt3','energy_top_z','access_low_z','access_n_z_lt_m2','co2_top2_share','co2_top10_share','freq_ren','freq_access','gdp_quartiles','conditional_col_pct','band_marginal_all','ren_by_income','income_n','missing_2020','dens_with_comma','lowcarbon_over100','incomplete_countries']}, indent=1, default=str))
print(pd.DataFrame(out['desc']).T.round(2).to_string())
print(pd.DataFrame(out['corr']).to_string())
print(ct)
print(trend.round(1).to_string())

# ======================= FIGURES =======================
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import logging; logging.getLogger('matplotlib.font_manager').setLevel(logging.ERROR)  # hide 'font not found' notices; a fallback font is used
plt.rcParams.update({'font.family': ['Arial', 'Liberation Sans', 'DejaVu Sans'], 'font.size': 9.5, 'axes.edgecolor': '#8a8984', 'axes.linewidth': 0.6,
    'axes.labelcolor': '#2b2b2a', 'xtick.color': '#52514e', 'ytick.color': '#52514e', 'axes.titlesize': 10.5,
    'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.color': '#e6e5e1', 'grid.linewidth': 0.6, 'axes.axisbelow': True, 'figure.dpi': 200,
    'savefig.bbox': 'tight', 'savefig.facecolor': 'white', 'legend.frameon': False})
B1, O2, A3 = '#2a78d6', '#eb6834', '#1baf7a'; INK = '#2b2b2a'; MUTED = '#6f6e69'
ORD = ['#86b6ef', '#3987e5', '#1c5cab', '#0d366b']
y = pd.read_csv('output/clean_2019.csv'); R = json.load(open('output/results.json'))
groups = ['Q1 Low', 'Q2 Lower-middle', 'Q3 Upper-middle', 'Q4 High']

# Figure 1: renewable share histogram + ogive
fr = [n for _, n in R['freq_ren']]; labels = [f'{k*10}–{k*10+10}' for k in range(10)]
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw={'wspace': 0.28})
ax[0].bar(np.arange(10) * 10 + 5, fr, width=9.4, color=B1)
ax[0].set_xticks(range(0, 101, 10)); ax[0].set_xlim(0, 100)
ax[0].set_xlabel('Renewable share of final energy consumption (%)'); ax[0].set_ylabel('Number of countries')
ax[0].set_title('(a) Histogram, class width 10'); ax[0].grid(axis='x', visible=False)
cum = np.cumsum(fr) / sum(fr) * 100
ax[1].plot([0] + list(range(10, 101, 10)), [0] + list(cum), color=B1, lw=2, marker='o', ms=4.5)
ax[1].set_xlim(0, 100); ax[1].set_ylim(0, 100); ax[1].set_xticks(range(0, 101, 20))
ax[1].set_xlabel('Renewable share of final energy consumption (%)'); ax[1].set_ylabel('Cumulative % of countries')
ax[1].set_title('(b) Ogive (cumulative relative frequency)')
med = R['desc']['ren_share']['median']
ax[1].plot([0, med], [50, 50], color=MUTED, lw=0.8); ax[1].plot([med, med], [0, 50], color=MUTED, lw=0.8)
ax[1].text(med + 2, 4, f'Median = {med:.1f}%', color=INK, fontsize=8.5)
ax[1].annotate(f'{cum[1]:.0f}% of countries\nbelow 20%', (20, cum[1]), xytext=(48, 30), color=INK, fontsize=8.5,
               arrowprops=dict(arrowstyle='-', color=MUTED, lw=0.7))
fig.savefig('output/fig1_renewable_share_distribution.png'); plt.close(fig)

# Figure 2: skew in two directions with mean / median lines
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw={'wspace': 0.28})
a = y.elec_access.dropna(); e = y.energy_pc.dropna() / 1000
ax[0].hist(a, bins=np.arange(0, 110, 10), color=B1, rwidth=0.94)
ax[0].set_xlim(0, 100); ax[0].set_xticks(range(0, 101, 20))
ax[0].set_xlabel('Access to electricity (% of population)'); ax[0].set_ylabel('Number of countries')
ax[0].set_title('(a) Electricity access: left-skewed')
ax[1].hist(e, bins=np.arange(0, 220, 20), color=B1, rwidth=0.94)
ax[1].set_xlim(0, 220); ax[1].set_xlabel('Primary energy per person (thousand kWh)'); ax[1].set_title('(b) Energy per person: right-skewed')
for axx, s, unit, fmt in [(ax[0], a, '%', '{:.1f}%'), (ax[1], e, 'k', '{:.1f}k')]:
    top = axx.get_ylim()[1]
    m, md = s.mean(), s.median()
    axx.axvline(m, color=O2, lw=1.6); axx.axvline(md, color=INK, lw=1.2, ls=(0, (1, 0)))
    axx.grid(axis='x', visible=False)
ax[0].set_ylim(0, 145); lim0 = 145; ax[0].text(a.mean() - 2, 100, f'Mean\n{a.mean():.1f}%', ha='right', color=O2, fontsize=8.5)
ax[0].text(100, 127, f'Median {a.median():.1f}%', ha='right', color=INK, fontsize=8.5)
lim1 = ax[1].get_ylim()[1]; ax[1].text(e.median() + 3, lim1 * 0.80, f'Median {e.median():.1f}k', ha='left', color=INK, fontsize=8.5)
ax[1].text(e.mean() + 3, lim1 * 0.62, f'Mean {e.mean():.1f}k', ha='left', color=O2, fontsize=8.5)
ax[1].annotate('Qatar 208k', (208, 1), xytext=(165, lim1 * 0.30), fontsize=8, color=MUTED, arrowprops=dict(arrowstyle='-', color=MUTED, lw=0.7))
fig.savefig('output/fig2_skewness_mean_median.png'); plt.close(fig)

# Figure 5: boxplots of renewable share by income group
fig, ax = plt.subplots(figsize=(7.2, 3.1))
data = [y[y.income == g].ren_share.dropna() for g in groups]
bp = ax.boxplot(data, orientation='horizontal', widths=0.5, patch_artist=True, whis=1.5,
                medianprops=dict(color='white', lw=2), boxprops=dict(facecolor=B1, edgecolor=B1),
                whiskerprops=dict(color=MUTED, lw=1), capprops=dict(color=MUTED, lw=1),
                flierprops=dict(marker='o', ms=4, mfc='white', mec=B1, mew=1))
ns = [len(d) for d in data]
ax.set_yticks(range(1, 5)); ax.set_yticklabels([f'{g}\n(n = {n})' for g, n in zip(['Q1 Low income', 'Q2 Lower-middle', 'Q3 Upper-middle', 'Q4 High income'], ns)])
ax.invert_yaxis(); ax.set_xlim(0, 100); ax.set_xlabel('Renewable share of final energy consumption (%)')
for i, d in enumerate(data, start=1):
    ax.text(d.median(), i - 0.36, f'median {d.median():.1f}%', ha='center', va='bottom', fontsize=8, color=INK)
for i, g in enumerate(groups, start=1):
    d = y[y.income == g]; q1, q3 = d.ren_share.quantile([.25, .75]); up = q3 + 1.5 * (q3 - q1)
    for _, rw in d[d.ren_share > up].iterrows():
        ax.text(rw.ren_share, i + 0.3, rw.country, ha='center', va='top', fontsize=7.5, color=MUTED)
ax.grid(axis='y', visible=False)
fig.savefig('output/fig5_boxplot_renewable_by_income.png'); plt.close(fig)

# Figure 4: scatter with least-squares line
s = y[['country', 'elec_access', 'ren_share']].dropna()
b, a0 = np.polyfit(s.elec_access, s.ren_share, 1); r = np.corrcoef(s.elec_access, s.ren_share)[0, 1]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.scatter(s.elec_access, s.ren_share, s=18, color=B1, alpha=0.75, edgecolor='white', linewidth=0.5)
xx = np.array([0, 100]); ax.plot(xx, a0 + b * xx, color=O2, lw=1.8)
ax.text(3, 6, f'Trend line: y = {a0:.1f} − {abs(b):.2f}x     r = {r:.2f},  r² = {r*r:.2f}', color=INK, fontsize=8.5)
lab = {'Somalia': (6, 3), 'Chad': (6, -2), 'Iceland': (-38, 2), 'Norway': (-36, -2), 'Gabon': (-32, 3), 'Ireland': (-34, -1), 'Qatar': (-26, 4)}
for c, (dx, dy) in lab.items():
    row = s[s.country == c].iloc[0]
    ax.annotate(c, (row.elec_access, row.ren_share), xytext=(row.elec_access + dx * 0.9, row.ren_share + dy), fontsize=8, color=INK,
                arrowprops=dict(arrowstyle='-', color=MUTED, lw=0.6))
ax.set_xlim(0, 102); ax.set_ylim(0, 100)
ax.set_xlabel('Access to electricity (% of population)'); ax.set_ylabel('Renewable share of final energy (%)')
fig.savefig('output/fig4_scatter_renewable_vs_access.png'); plt.close(fig)
json.dump({'slope': b, 'intercept': a0, 'r': r}, open('output/trend.json', 'w'))

# Figure 6: conditional distribution clustered bars
cond = R['conditional_col_pct']; bands = ['Low (<50%)', 'Partial (50-<90%)', 'High (90-<99.5%)', 'Universal (>=99.5%)']
blab = ['Low (<50%)', 'Partial (50–90%)', 'High (90–99.5%)', 'Universal (≥99.5%)']
fig, ax = plt.subplots(figsize=(7.2, 3.2))
w = 0.19; x = np.arange(4)
for k, (bd, bl) in enumerate(zip(bands, blab)):
    vals = [cond[g][bd] for g in groups]
    ax.bar(x + (k - 1.5) * (w + 0.015), vals, width=w, color=ORD[k], label=bl)
ax.set_xticks(x); ax.set_xticklabels(['Q1 Low income\n(n = 41)', 'Q2 Lower-middle\n(n = 40)', 'Q3 Upper-middle\n(n = 40)', 'Q4 High income\n(n = 40)'])
ax.set_ylim(0, 105); ax.set_ylabel('% of countries in income group'); ax.grid(axis='x', visible=False)
ax.legend(title='Electricity access band', ncol=4, loc='upper center', bbox_to_anchor=(0.5, 1.2), fontsize=8.5, title_fontsize=8.5)
for g_i, g in enumerate(groups):
    k = 0 if g_i == 0 else 3; v = cond[g][bands[k]]
    ax.text(g_i + (k - 1.5) * (w + 0.015), v + 1.5, f'{v:.0f}%', ha='center', fontsize=8, color=INK)
fig.savefig('output/fig6_conditional_access_by_income.png'); plt.close(fig)

# Figure 3: trends
t = pd.DataFrame(R['trend'])
fig, ax = plt.subplots(figsize=(7.2, 3.3))
series = [('access_mean', 'Mean access to electricity', B1), ('ren_mean', 'Mean renewable share of final energy', O2),
          ('global_ren_elec_pct', 'Renewables share of world electricity', A3)]
for col, lab_, colr in series:
    ax.plot(t.year, t[col], color=colr, lw=2)
    off = {'access_mean': -5, 'ren_mean': 4, 'global_ren_elec_pct': -9}[col]
    ax.text(2000.3, t[col].iloc[0] + off, f'{lab_}: {t[col].iloc[0]:.1f}% (2000) → {t[col].iloc[-1]:.1f}% (2019)', va='bottom' if off > 0 else 'top', fontsize=8.5, color=INK)
    ax.plot([2019], [t[col].iloc[-1]], 'o', color=colr, ms=4)
ax.set_xlim(2000, 2019); ax.set_ylim(0, 100); ax.set_xticks(range(2000, 2020, 3)); ax.set_ylabel('%')
fig.savefig('output/fig3_trends_2000_2019.png'); plt.close(fig)
print('ok', b, a0, r)
