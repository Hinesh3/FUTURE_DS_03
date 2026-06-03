

import os
import warnings
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib.gridspec import GridSpec
import seaborn as sns

warnings.filterwarnings('ignore')

# -- paths --
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(CURRENT_DIR, 'dataset')):
    BASE_DIR = CURRENT_DIR
else:
    BASE_DIR = os.path.dirname(CURRENT_DIR)
DATA_PATH = os.path.join(BASE_DIR, 'dataset', 'bank-full.csv')
IMG_DIR = os.path.join(BASE_DIR, 'images')
os.makedirs(IMG_DIR, exist_ok=True)

# ============================================
# 1. LOAD & CLEAN
# ============================================
print("Loading Bank Marketing dataset...")
df = pd.read_csv(DATA_PATH, sep=';')

# Create derived features
df['Subscribed'] = (df['y'] == 'yes').astype(int)

# Duration buckets
def duration_bucket(d):
    if d == 0: return 'No Contact'
    elif d <= 60: return '0-1 min'
    elif d <= 180: return '1-3 min'
    elif d <= 300: return '3-5 min'
    elif d <= 600: return '5-10 min'
    else: return '10+ min'
df['Duration_Bucket'] = df['duration'].apply(duration_bucket)

# Age groups
def age_group(a):
    if a < 25: return '18-24'
    elif a < 35: return '25-34'
    elif a < 45: return '35-44'
    elif a < 55: return '45-54'
    elif a < 65: return '55-64'
    else: return '65+'
df['Age_Group'] = df['age'].apply(age_group)

# Balance tiers
def balance_tier(b):
    if b < 0: return 'Negative'
    elif b == 0: return 'Zero'
    elif b <= 500: return 'Low'
    elif b <= 2000: return 'Medium'
    elif b <= 5000: return 'High'
    else: return 'Very High'
df['Balance_Tier'] = df['balance'].apply(balance_tier)

# Campaign intensity
def campaign_group(c):
    if c == 1: return '1 Contact'
    elif c <= 3: return '2-3 Contacts'
    elif c <= 5: return '4-5 Contacts'
    else: return '6+ Contacts'
df['Campaign_Group'] = df['campaign'].apply(campaign_group)

# Month order mapping
month_order = ['jan', 'feb', 'mar', 'apr', 'may', 'jun',
               'jul', 'aug', 'sep', 'oct', 'nov', 'dec']
month_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

# Funnel stages
total_contacted = len(df)
engaged = df[df['duration'] > 0]  # Had meaningful contact
total_engaged = len(engaged)
prev_success = df[df['poutcome'] == 'success']
total_prev_success = len(prev_success)
converted = df[df['Subscribed'] == 1]
total_converted = len(converted)

# Stats
total = len(df)
subscribed = int(df['Subscribed'].sum())
not_subscribed = total - subscribed
conversion_rate = subscribed / total * 100
avg_duration = df['duration'].mean()
avg_balance = df['balance'].mean()
avg_campaign = df['campaign'].mean()
avg_age = df['age'].mean()

print(f"Total: {total:,}, Subscribed: {subscribed:,} ({conversion_rate:.1f}%)")

# ============================================
# LIGHT THEME SETUP (matches Task 2)
# ============================================
BG_COLOR = '#F3F4F6'
CARD_BG = '#FFFFFF'
GRID_COLOR = '#E5E7EB'
TEXT_COLOR = '#1F2937'
TEXT_MUTED = '#6B7280'
WHITE = '#FFFFFF'

C_RED = '#EF4444'
C_BLUE = '#3B82F6'
C_GREEN = '#10B981'
C_AMBER = '#F59E0B'
C_PURPLE = '#8B5CF6'
C_CYAN = '#06B6D4'
C_PINK = '#EC4899'
C_LIME = '#84CC16'
C_INDIGO = '#6366F1'
C_ORANGE = '#F97316'
C_TEAL = '#14B8A6'
C_ROSE = '#F43F5E'

def save(fig, name):
    path = os.path.join(IMG_DIR, name)
    fig.savefig(path, dpi=180, bbox_inches='tight', pad_inches=0.4, facecolor=BG_COLOR)
    plt.close(fig)
    print(f"  Saved: {name}")

def style_ax(ax, title='', xlabel='', ylabel=''):
    """Apply theme to an axis"""
    ax.set_facecolor(CARD_BG)
    ax.set_title(title, color=TEXT_COLOR, fontsize=11, fontweight='bold', pad=10, loc='left')
    ax.set_xlabel(xlabel, color=TEXT_MUTED, fontsize=8)
    ax.set_ylabel(ylabel, color=TEXT_MUTED, fontsize=8)
    ax.tick_params(colors=TEXT_MUTED, labelsize=8)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color(GRID_COLOR)
    ax.spines['bottom'].set_color(GRID_COLOR)
    ax.grid(axis='y', color=GRID_COLOR, alpha=0.5, linewidth=0.5)
    for spine in ax.spines.values():
        spine.set_linewidth(0.5)

# ============================================
# IMAGE 1: MARKETING FUNNEL OVERVIEW DASHBOARD
# ============================================
print("\nGenerating Dashboard Image 1: Funnel Overview...")

fig = plt.figure(figsize=(16, 10), facecolor=BG_COLOR)
gs = GridSpec(3, 3, figure=fig, hspace=0.45, wspace=0.3,
             top=0.82, bottom=0.05, left=0.05, right=0.97)

# ── HEADER ──
fig.text(0.5, 0.96, 'MARKETING FUNNEL & CONVERSION PERFORMANCE DASHBOARD',
         ha='center', va='center', fontsize=18, fontweight='bold',
         color=TEXT_COLOR, fontfamily='sans-serif')

kpi_data = [
    ('Total Contacts', f'{total/1000:.1f}k', C_CYAN),
    ('Conversion Rate', f'{conversion_rate:.1f}%', C_GREEN),
    ('Avg Call Duration', f'{avg_duration:.0f}s', C_PURPLE),
]
for i, (label, value, color) in enumerate(kpi_data):
    x_pos = 0.18 + i * 0.32
    fig.text(x_pos, 0.90, label, ha='center', va='center',
             fontsize=9, color=TEXT_MUTED, fontweight='500')
    fig.text(x_pos, 0.86, value, ha='center', va='center',
             fontsize=22, color=color, fontweight='bold')

# ── ROW 1 ──

# 1. Funnel Stage Drop-off
ax1 = fig.add_subplot(gs[0, 0])
funnel_stages = ['Contacted', 'Engaged\n(Duration>0)', 'Converted\n(Subscribed)']
funnel_values = [total_contacted, total_engaged, total_converted]
funnel_colors = [C_BLUE, C_AMBER, C_GREEN]
bars1 = ax1.bar(range(len(funnel_stages)), funnel_values,
                color=funnel_colors, width=0.55, edgecolor='none')
ax1.set_xticks(range(len(funnel_stages)))
ax1.set_xticklabels(funnel_stages, fontsize=7, color=TEXT_MUTED)
style_ax(ax1, title='Marketing Funnel Flow')
for bar, val in zip(bars1, funnel_values):
    ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + total*0.01,
             f'{val:,}', ha='center', fontsize=8, color=TEXT_COLOR, fontweight='bold')

# 2. Conversion by Contact Channel
ax2 = fig.add_subplot(gs[0, 1])
channel_ct = pd.crosstab(df['contact'], df['y'])
channel_order = ['cellular', 'telephone', 'unknown']
channel_ct = channel_ct.reindex(channel_order, fill_value=0)
x_pos2 = np.arange(len(channel_order))
w2 = 0.35
bars_no = ax2.bar(x_pos2 - w2/2, channel_ct['no'], w2, color=C_BLUE, edgecolor='none', label='No')
bars_yes = ax2.bar(x_pos2 + w2/2, channel_ct['yes'], w2, color=C_GREEN, edgecolor='none', label='Yes')
ax2.set_xticks(x_pos2)
ax2.set_xticklabels(['Cellular', 'Telephone', 'Unknown'], fontsize=8, color=TEXT_MUTED)
style_ax(ax2, title='Conversion by Contact Channel')
ax2.legend(fontsize=7, frameon=False, labelcolor=TEXT_MUTED)
for b in bars_yes:
    ax2.text(b.get_x() + b.get_width()/2., b.get_height() + 25,
             str(int(b.get_height())), ha='center', fontsize=7, color=TEXT_COLOR, fontweight='bold')

# 3. Conversion by Job Type (horizontal bar)
ax3 = fig.add_subplot(gs[0, 2])
job_conv = df.groupby('job')['Subscribed'].mean().sort_values() * 100
bars3 = ax3.barh(range(len(job_conv)), job_conv.values, color=C_INDIGO, height=0.6, edgecolor='none')
ax3.set_yticks(range(len(job_conv)))
ax3.set_yticklabels(job_conv.index, fontsize=6.5, color=TEXT_MUTED)
style_ax(ax3, title='Conversion Rate % by Job Type')
ax3.grid(axis='y', visible=False)
ax3.grid(axis='x', color=GRID_COLOR, alpha=0.5, linewidth=0.5)
for i, val in enumerate(job_conv.values):
    ax3.text(val + 0.3, i, f'{val:.1f}%', va='center', fontsize=6.5, color=TEXT_COLOR, fontweight='bold')

# ── ROW 2 ──

# 4. Age Group Conversion
ax4 = fig.add_subplot(gs[1, 0])
age_order = ['18-24', '25-34', '35-44', '45-54', '55-64', '65+']
age_conv = df.groupby('Age_Group')['Subscribed'].mean().reindex(age_order) * 100
age_counts = df.groupby('Age_Group').size().reindex(age_order)
ax4_twin = ax4.twinx()
bars4 = ax4.bar(range(len(age_order)), age_counts.values,
                color=C_BLUE, alpha=0.4, width=0.6, edgecolor='none', label='Count')
line4 = ax4_twin.plot(range(len(age_order)), age_conv.values, color=C_RED,
                      linewidth=2.5, marker='o', markersize=7, markerfacecolor=CARD_BG,
                      markeredgecolor=C_RED, markeredgewidth=2, zorder=3, label='Conv %')
ax4.set_xticks(range(len(age_order)))
ax4.set_xticklabels(age_order, fontsize=8, color=TEXT_MUTED)
style_ax(ax4, title='Age Group: Volume & Conversion')
ax4_twin.spines['top'].set_visible(False)
ax4_twin.spines['right'].set_color(GRID_COLOR)
ax4_twin.spines['right'].set_linewidth(0.5)
ax4_twin.tick_params(colors=TEXT_MUTED, labelsize=7)
ax4_twin.set_ylabel('Conv %', color=TEXT_MUTED, fontsize=7)
for i, val in enumerate(age_conv.values):
    ax4_twin.text(i, val + 1.2, f'{val:.1f}%', ha='center', fontsize=7, color=C_RED, fontweight='bold')

# 5. Education Level Conversion
ax5 = fig.add_subplot(gs[1, 1])
edu_order = ['primary', 'secondary', 'tertiary', 'unknown']
edu_ct = pd.crosstab(df['education'], df['y']).reindex(edu_order, fill_value=0)
x_pos5 = np.arange(len(edu_order))
w5 = 0.35
bars5_no = ax5.bar(x_pos5 - w5/2, edu_ct['no'], w5, color=C_BLUE, edgecolor='none', label='No')
bars5_yes = ax5.bar(x_pos5 + w5/2, edu_ct['yes'], w5, color=C_GREEN, edgecolor='none', label='Yes')
ax5.set_xticks(x_pos5)
ax5.set_xticklabels(['Primary', 'Secondary', 'Tertiary', 'Unknown'], fontsize=7, color=TEXT_MUTED)
style_ax(ax5, title='Conversion by Education Level')
ax5.legend(fontsize=7, frameon=False, labelcolor=TEXT_MUTED)

# 6. Overall Conversion Donut
ax6 = fig.add_subplot(gs[1, 2])
colors_dist = [C_BLUE, C_GREEN]
wedges, texts, autotexts = ax6.pie(
    [not_subscribed, subscribed], labels=None, colors=colors_dist,
    autopct='%1.1f%%', startangle=90, pctdistance=0.75,
    wedgeprops={'width': 0.4, 'linewidth': 2, 'edgecolor': CARD_BG}
)
for t in autotexts:
    t.set_fontsize(9)
    t.set_color(WHITE)
    t.set_fontweight('bold')
ax6.legend(['Not Subscribed', 'Subscribed'], loc='center', bbox_to_anchor=(0.5, 0.5),
           fontsize=7, frameon=False, labelcolor=TEXT_MUTED)
ax6.set_title('Overall Conversion Distribution', color=TEXT_COLOR, fontsize=11, fontweight='bold', pad=10, loc='left')
ax6.set_facecolor(CARD_BG)

# ── ROW 3 ──

# 7. Duration vs Conversion (scatter)
ax7 = fig.add_subplot(gs[2, 0])
not_sub_df = df[df['Subscribed'] == 0].sample(min(2000, len(df[df['Subscribed'] == 0])), random_state=42)
sub_df = df[df['Subscribed'] == 1].sample(min(2000, len(df[df['Subscribed'] == 1])), random_state=42)
ax7.scatter(not_sub_df['duration'], not_sub_df['balance'], c=C_BLUE, alpha=0.2, s=8, edgecolors='none', label='No')
ax7.scatter(sub_df['duration'], sub_df['balance'], c=C_GREEN, alpha=0.5, s=8, edgecolors='none', label='Yes')
style_ax(ax7, title='Duration vs Balance', xlabel='Call Duration (s)', ylabel='Balance (EUR)')
ax7.legend(fontsize=7, frameon=False, labelcolor=TEXT_MUTED)
ax7.grid(False)

# 8. Balance Tier Conversion
ax8 = fig.add_subplot(gs[2, 1])
bal_order = ['Negative', 'Zero', 'Low', 'Medium', 'High', 'Very High']
bal_conv = df.groupby('Balance_Tier')['Subscribed'].mean().reindex(bal_order) * 100
bars8 = ax8.bar(range(len(bal_order)), bal_conv.values,
                color=[C_RED, C_AMBER, C_AMBER, C_GREEN, C_GREEN, C_CYAN], width=0.55, edgecolor='none')
ax8.set_xticks(range(len(bal_order)))
ax8.set_xticklabels(bal_order, fontsize=6.5, color=TEXT_MUTED, rotation=15)
style_ax(ax8, title='Conversion % by Balance Tier')
for bar, val in zip(bars8, bal_conv.values):
    ax8.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.3,
             f'{val:.1f}%', ha='center', fontsize=8, color=TEXT_COLOR, fontweight='bold')

# 9. Marital Status Conversion
ax9 = fig.add_subplot(gs[2, 2])
marital_ct = pd.crosstab(df['marital'], df['y'])
marital_order = ['divorced', 'married', 'single']
marital_ct = marital_ct.reindex(marital_order, fill_value=0)
x_pos9 = np.arange(len(marital_order))
w9 = 0.35
bars9_no = ax9.bar(x_pos9 - w9/2, marital_ct['no'], w9, color=C_BLUE, edgecolor='none', label='No')
bars9_yes = ax9.bar(x_pos9 + w9/2, marital_ct['yes'], w9, color=C_GREEN, edgecolor='none', label='Yes')
ax9.set_xticks(x_pos9)
ax9.set_xticklabels(['Divorced', 'Married', 'Single'], fontsize=8, color=TEXT_MUTED)
style_ax(ax9, title='Conversion by Marital Status')
ax9.legend(fontsize=7, frameon=False, labelcolor=TEXT_MUTED)
for b in bars9_yes:
    ax9.text(b.get_x() + b.get_width()/2., b.get_height() + 25,
             str(int(b.get_height())), ha='center', fontsize=7, color=TEXT_COLOR, fontweight='bold')

save(fig, 'dashboard_funnel_overview.png')


# ============================================
# IMAGE 2: CAMPAIGN & CHANNEL OPTIMIZATION
# ============================================
print("Generating Dashboard Image 2: Campaign & Channel Optimization...")

fig2 = plt.figure(figsize=(16, 10), facecolor=BG_COLOR)
gs2 = GridSpec(3, 3, figure=fig2, hspace=0.45, wspace=0.3,
              top=0.82, bottom=0.05, left=0.05, right=0.97)

# Best performing month
monthly_conv = df.groupby('month')['Subscribed'].mean().reindex(month_order) * 100
best_month_idx = monthly_conv.values.argmax()
best_month = month_labels[best_month_idx]
best_month_rate = monthly_conv.values[best_month_idx]

# Channel rates
channel_rates = df.groupby('contact')['Subscribed'].mean() * 100
best_channel = channel_rates.idxmax()
best_channel_rate = channel_rates.max()

# Previous success
prev_success_rate = df[df['poutcome'] == 'success']['Subscribed'].mean() * 100

# ── HEADER ──
fig2.text(0.5, 0.96, 'CAMPAIGN OPTIMIZATION & CHANNEL PERFORMANCE DASHBOARD',
          ha='center', va='center', fontsize=18, fontweight='bold',
          color=TEXT_COLOR, fontfamily='sans-serif')

kpi2 = [
    ('Best Month', f'{best_month} ({best_month_rate:.1f}%)', C_GREEN),
    ('Best Channel', f'{best_channel.title()} ({best_channel_rate:.1f}%)', C_CYAN),
    ('Prev Success Conv', f'{prev_success_rate:.1f}%', C_PURPLE),
]
for i, (label, value, color) in enumerate(kpi2):
    x_pos = 0.18 + i * 0.32
    fig2.text(x_pos, 0.90, label, ha='center', fontsize=9, color=TEXT_MUTED, fontweight='500')
    fig2.text(x_pos, 0.86, value, ha='center', fontsize=16, color=color, fontweight='bold')

# ── ROW 1 ──

# 1. Monthly Conversion Trend
ax21 = fig2.add_subplot(gs2[0, 0:2])
monthly_counts = df.groupby('month').size().reindex(month_order, fill_value=0)
monthly_conv_vals = monthly_conv.values

ax21_twin = ax21.twinx()
bars21 = ax21.bar(range(12), monthly_counts.values,
                  color=C_BLUE, alpha=0.35, width=0.6, edgecolor='none', label='Volume')
ax21_twin.plot(range(12), monthly_conv_vals, color=C_RED,
               linewidth=2.5, marker='o', markersize=7, markerfacecolor=CARD_BG,
               markeredgecolor=C_RED, markeredgewidth=2, zorder=3, label='Conv %')
ax21.set_xticks(range(12))
ax21.set_xticklabels(month_labels, fontsize=7, color=TEXT_MUTED)
style_ax(ax21, title='Monthly Campaign Volume & Conversion Rate')
ax21_twin.spines['top'].set_visible(False)
ax21_twin.spines['right'].set_color(GRID_COLOR)
ax21_twin.spines['right'].set_linewidth(0.5)
ax21_twin.tick_params(colors=TEXT_MUTED, labelsize=7)
ax21_twin.set_ylabel('Conversion %', color=TEXT_MUTED, fontsize=7)
for i, val in enumerate(monthly_conv_vals):
    ax21_twin.text(i, val + 0.8, f'{val:.1f}%', ha='center', fontsize=6, color=C_RED, fontweight='bold')

# 2. Previous Campaign Outcome Effect
ax22 = fig2.add_subplot(gs2[0, 2])
pout_order = ['failure', 'other', 'success', 'unknown']
pout_conv = df.groupby('poutcome')['Subscribed'].mean().reindex(pout_order) * 100
pout_colors = [C_RED, C_AMBER, C_GREEN, C_BLUE]
bars22 = ax22.bar(range(len(pout_order)), pout_conv.values,
                  color=pout_colors, width=0.55, edgecolor='none')
ax22.set_xticks(range(len(pout_order)))
ax22.set_xticklabels(['Failure', 'Other', 'Success', 'Unknown'], fontsize=7, color=TEXT_MUTED)
style_ax(ax22, title='Previous Outcome -> Conversion %')
for bar, val in zip(bars22, pout_conv.values):
    ax22.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.5,
             f'{val:.1f}%', ha='center', fontsize=9, color=TEXT_COLOR, fontweight='bold')

# ── ROW 2 ──

# 3. Contact Frequency Impact
ax23 = fig2.add_subplot(gs2[1, 0])
camp_order = ['1 Contact', '2-3 Contacts', '4-5 Contacts', '6+ Contacts']
camp_conv = df.groupby('Campaign_Group')['Subscribed'].mean().reindex(camp_order) * 100
camp_counts = df.groupby('Campaign_Group').size().reindex(camp_order)
bars23 = ax23.bar(range(len(camp_order)), camp_conv.values,
                  color=[C_GREEN, C_CYAN, C_AMBER, C_RED], width=0.55, edgecolor='none')
ax23.set_xticks(range(len(camp_order)))
ax23.set_xticklabels(camp_order, fontsize=7, color=TEXT_MUTED)
style_ax(ax23, title='Contact Frequency vs Conversion %')
for bar, val in zip(bars23, camp_conv.values):
    ax23.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.3,
             f'{val:.1f}%', ha='center', fontsize=9, color=TEXT_COLOR, fontweight='bold')

# 4. Housing & Loan Impact
ax24 = fig2.add_subplot(gs2[1, 1])
housing_rate = df.groupby('housing')['Subscribed'].mean() * 100
loan_rate = df.groupby('loan')['Subscribed'].mean() * 100
x_pos24 = np.arange(2)
w24 = 0.3
bars_h = ax24.bar(x_pos24 - w24/2, [housing_rate['no'], housing_rate['yes']], w24,
                  color=C_PINK, edgecolor='none', label='Housing Loan')
bars_l = ax24.bar(x_pos24 + w24/2, [loan_rate['no'], loan_rate['yes']], w24,
                  color=C_CYAN, edgecolor='none', label='Personal Loan')
ax24.set_xticks(x_pos24)
ax24.set_xticklabels(['No', 'Yes'], fontsize=9, color=TEXT_MUTED)
style_ax(ax24, title='Loan Status vs Conversion %')
ax24.legend(fontsize=7, frameon=False, labelcolor=TEXT_MUTED)
for bar in list(bars_h) + list(bars_l):
    h = bar.get_height()
    ax24.text(bar.get_x() + bar.get_width()/2., h + 0.3,
             f'{h:.1f}%', ha='center', fontsize=7, color=TEXT_COLOR, fontweight='bold')

# 5. Default Status Impact
ax25 = fig2.add_subplot(gs2[1, 2])
default_ct = pd.crosstab(df['default'], df['y'])
default_order = ['no', 'yes']
default_ct = default_ct.reindex(default_order, fill_value=0)
x_pos25 = np.arange(len(default_order))
w25 = 0.35
bars25_no = ax25.bar(x_pos25 - w25/2, default_ct['no'], w25, color=C_BLUE, edgecolor='none', label='Not Subscribed')
bars25_yes = ax25.bar(x_pos25 + w25/2, default_ct['yes'], w25, color=C_GREEN, edgecolor='none', label='Subscribed')
ax25.set_xticks(x_pos25)
ax25.set_xticklabels(['No Default', 'Has Default'], fontsize=8, color=TEXT_MUTED)
style_ax(ax25, title='Credit Default vs Conversion')
ax25.legend(fontsize=7, frameon=False, labelcolor=TEXT_MUTED)

# ── ROW 3 ──

# 6. Duration Distribution by Outcome
ax26 = fig2.add_subplot(gs2[2, 0])
ax26.hist(df[df['Subscribed'] == 0]['duration'], bins=30, alpha=0.6, color=C_BLUE,
          edgecolor='none', label='Not Subscribed')
ax26.hist(df[df['Subscribed'] == 1]['duration'], bins=30, alpha=0.7, color=C_GREEN,
          edgecolor='none', label='Subscribed')
style_ax(ax26, title='Call Duration Distribution', xlabel='Duration (seconds)')
ax26.legend(fontsize=7, frameon=False, labelcolor=TEXT_MUTED)

# 7. Conversion by Duration Bucket (line)
ax27 = fig2.add_subplot(gs2[2, 1])
dur_order = ['No Contact', '0-1 min', '1-3 min', '3-5 min', '5-10 min', '10+ min']
dur_conv = df.groupby('Duration_Bucket')['Subscribed'].mean().reindex(dur_order) * 100
ax27.plot(range(len(dur_order)), dur_conv.values, color=C_GREEN,
          linewidth=2.5, marker='o', markersize=7, markerfacecolor=CARD_BG,
          markeredgecolor=C_GREEN, markeredgewidth=2, zorder=3)
ax27.fill_between(range(len(dur_order)), dur_conv.values, alpha=0.15, color=C_GREEN)
ax27.set_xticks(range(len(dur_order)))
ax27.set_xticklabels(dur_order, fontsize=6.5, color=TEXT_MUTED, rotation=15)
style_ax(ax27, title='Conversion % by Call Duration')
for i, val in enumerate(dur_conv.values):
    ax27.text(i, val + 1.5, f'{val:.1f}%', ha='center', fontsize=7, color=C_GREEN, fontweight='bold')

# 8. Channel Conversion Rate Comparison
ax28 = fig2.add_subplot(gs2[2, 2])
channel_rates_all = df.groupby('contact')['Subscribed'].mean().reindex(['cellular', 'telephone', 'unknown']) * 100
channel_counts_all = df.groupby('contact').size().reindex(['cellular', 'telephone', 'unknown'])

ax28_twin = ax28.twinx()
bars28 = ax28.bar(range(3), channel_counts_all.values,
                  color=[C_GREEN, C_AMBER, C_BLUE], alpha=0.4, width=0.5, edgecolor='none')
ax28_twin.bar(np.arange(3) + 0.25, channel_rates_all.values, width=0.25,
              color=[C_GREEN, C_AMBER, C_BLUE], edgecolor='none')
ax28.set_xticks(range(3))
ax28.set_xticklabels(['Cellular', 'Telephone', 'Unknown'], fontsize=8, color=TEXT_MUTED)
style_ax(ax28, title='Channel: Volume vs Conversion %')
ax28_twin.spines['top'].set_visible(False)
ax28_twin.spines['right'].set_color(GRID_COLOR)
ax28_twin.spines['right'].set_linewidth(0.5)
ax28_twin.tick_params(colors=TEXT_MUTED, labelsize=7)
ax28_twin.set_ylabel('Conv %', color=TEXT_MUTED, fontsize=7)
for i, val in enumerate(channel_rates_all.values):
    ax28_twin.text(i + 0.25, val + 0.4, f'{val:.1f}%', ha='center', fontsize=8, color=TEXT_COLOR, fontweight='bold')

save(fig2, 'dashboard_channel_optimization.png')


# ============================================
# FULL ANALYSIS CONSOLE PRINTOUT
# ============================================
print("\n" + "="*70)
print("          BANK MARKETING FUNNEL & CONVERSION ANALYSIS REPORT         ")
print("="*70)
print(f"  Total Contacts Analyzed  : {total:,}")
print(f"  Subscribed (Converted)   : {subscribed:,} ({conversion_rate:.1f}%)")
print(f"  Not Subscribed           : {not_subscribed:,} ({100-conversion_rate:.1f}%)")
print(f"  Average Call Duration    : {avg_duration:.0f} seconds")
print(f"  Average Client Balance   : EUR {avg_balance:,.0f}")
print(f"  Average Campaign Contacts: {avg_campaign:.1f}")
print(f"  Average Client Age       : {avg_age:.0f} years")

print("\n" + "-"*70)
print("  1. FUNNEL STAGE ANALYSIS (Drop-off Points)")
print("-"*70)
print(f"    Stage 1 -> Contacted            : {total_contacted:,} (100.0%)")
engaged_pct = total_engaged / total_contacted * 100
print(f"    Stage 2 -> Engaged (dur > 0)    : {total_engaged:,} ({engaged_pct:.1f}%)")
conv_pct = total_converted / total_contacted * 100
print(f"    Stage 3 -> Converted (y = yes)  : {total_converted:,} ({conv_pct:.1f}%)")
dropoff_1_2 = total_contacted - total_engaged
dropoff_2_3 = total_engaged - total_converted
print(f"    Drop-off: Contacted->Engaged    : {dropoff_1_2:,} ({dropoff_1_2/total_contacted*100:.1f}%)")
print(f"    Drop-off: Engaged->Converted    : {dropoff_2_3:,} ({dropoff_2_3/total_engaged*100:.1f}%)")

print("\n" + "-"*70)
print("  2. CONTACT CHANNEL PERFORMANCE")
print("-"*70)
for ch in ['cellular', 'telephone', 'unknown']:
    ch_total = df[df['contact'] == ch].shape[0]
    ch_conv = df[(df['contact'] == ch) & (df['Subscribed'] == 1)].shape[0]
    ch_rate = ch_conv / ch_total * 100 if ch_total > 0 else 0
    print(f"    {ch.title():<12} : Conv Rate = {ch_rate:.1f}% | Total = {ch_total:,} (Converted = {ch_conv:,})")

print("\n" + "-"*70)
print("  3. JOB TYPE CONVERSION ANALYSIS")
print("-"*70)
job_rates = df.groupby('job')['Subscribed'].agg(['mean', 'sum', 'count'])
job_rates['mean'] = job_rates['mean'] * 100
job_rates = job_rates.sort_values('mean', ascending=False)
for idx, row in job_rates.iterrows():
    print(f"    {idx:<15} : Conv Rate = {row['mean']:.1f}% | Total = {int(row['count']):,} (Converted = {int(row['sum']):,})")

print("\n" + "-"*70)
print("  4. MONTHLY CAMPAIGN PERFORMANCE")
print("-"*70)
for i, m in enumerate(month_order):
    m_total = df[df['month'] == m].shape[0]
    m_conv = df[(df['month'] == m) & (df['Subscribed'] == 1)].shape[0]
    m_rate = m_conv / m_total * 100 if m_total > 0 else 0
    print(f"    {month_labels[i]:<5} : Conv Rate = {m_rate:.1f}% | Volume = {m_total:,} (Converted = {m_conv:,})")

print("\n" + "-"*70)
print("  5. CONTACT FREQUENCY vs CONVERSION")
print("-"*70)
for cg in camp_order:
    cg_total = df[df['Campaign_Group'] == cg].shape[0]
    cg_conv = df[(df['Campaign_Group'] == cg) & (df['Subscribed'] == 1)].shape[0]
    cg_rate = cg_conv / cg_total * 100 if cg_total > 0 else 0
    print(f"    {cg:<15} : Conv Rate = {cg_rate:.1f}% | Total = {cg_total:,}")

print("\n" + "-"*70)
print("  6. PREVIOUS CAMPAIGN OUTCOME EFFECT")
print("-"*70)
for po in ['failure', 'other', 'success', 'unknown']:
    po_total = df[df['poutcome'] == po].shape[0]
    po_conv = df[(df['poutcome'] == po) & (df['Subscribed'] == 1)].shape[0]
    po_rate = po_conv / po_total * 100 if po_total > 0 else 0
    print(f"    {po.title():<10} : Conv Rate = {po_rate:.1f}% | Total = {po_total:,}")

print("\n" + "-"*70)
print("  7. KEY BUSINESS INSIGHTS & RECOMMENDATIONS")
print("-"*70)

# Insight 1: Duration
avg_dur_conv = df[df['Subscribed'] == 1]['duration'].mean()
avg_dur_not = df[df['Subscribed'] == 0]['duration'].mean()
print(f"\n  [*] Insight 1: CALL DURATION IS THE STRONGEST PREDICTOR")
print(f"     Converted clients avg duration: {avg_dur_conv:.0f}s vs Non-converted: {avg_dur_not:.0f}s")
print(f"     -> Train agents on engagement techniques to extend meaningful call time.")

# Insight 2: Previous Success
print(f"\n  [*] Insight 2: PREVIOUS SUCCESS DRAMATICALLY BOOSTS CONVERSION")
print(f"     Clients with prior 'success' outcome convert at {prev_success_rate:.1f}%")
print(f"     -> Prioritize re-engaging previously successful leads in future campaigns.")

# Insight 3: Best channel
print(f"\n  [*] Insight 3: CELLULAR IS THE HIGHEST-CONVERTING CHANNEL")
print(f"     Cellular: {channel_rates.get('cellular', 0):.1f}% | Telephone: {channel_rates.get('telephone', 0):.1f}%")
print(f"     -> Allocate more budget to cellular outreach campaigns.")

# Insight 4: Job segments
top_jobs = job_rates.head(3)
print(f"\n  [*] Insight 4: STUDENTS & RETIREES ARE HIGH-VALUE SEGMENTS")
for idx, row in top_jobs.iterrows():
    print(f"     {idx}: {row['mean']:.1f}% conversion rate")
print(f"     -> Create targeted product offerings for these demographics.")

# Insight 5: Contact frequency
print(f"\n  [*] Insight 5: DIMINISHING RETURNS ON REPEATED CONTACTS")
for cg in camp_order:
    cg_rate = df[df['Campaign_Group'] == cg]['Subscribed'].mean() * 100
    print(f"     {cg}: {cg_rate:.1f}%")
print(f"     -> Limit contacts to 3 per campaign to optimize ROI.")

# Insight 6: Seasonal
print(f"\n  [*] Insight 6: STRONG SEASONAL PATTERNS IN CONVERSION")
top_months = monthly_conv.nlargest(3)
for m, val in top_months.items():
    m_idx = month_order.index(m)
    print(f"     {month_labels[m_idx]}: {val:.1f}%")
print(f"     -> Concentrate campaign efforts in high-conversion months.")

# Insight 7: Financial profile
print(f"\n  [*] Insight 7: FINANCIAL PROFILE MATTERS")
for bt in bal_order:
    bt_rate = df[df['Balance_Tier'] == bt]['Subscribed'].mean() * 100
    print(f"     Balance {bt}: {bt_rate:.1f}%")
print(f"     -> Target 'High' and 'Very High' balance clients for premium products.")

print("\n" + "="*70)
print("  Images saved to: " + IMG_DIR)
print("  All analysis compiled successfully!")
print("="*70)
