import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import f_oneway, ttest_ind, shapiro
import warnings
warnings.filterwarnings('ignore')

# Cấu hình hiển thị
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['figure.figsize'] = [14, 8]
plt.rcParams['font.size'] = 11
sns.set_palette("husl")

# Load dữ liệu
try:
    df = pd.read_csv('labeled_data_final.csv')
    print("✅ Đã load file 'labeled_data_final.csv' thành công.")
except FileNotFoundError:
    print("❌ Lỗi: Không tìm thấy file 'labeled_data_final.csv'.")
    exit()

# Định nghĩa các cột quan trọng
NRF9_nutrients = [
    'Protein (g)', 'Fiber, total dietary (g)', 'Vitamin A, RAE (mcg_RAE)',
    'Vitamin C (mg)', 'Vitamin E (alpha-tocopherol) (mg)', 'Calcium (mg)',
    'Iron\n(mg)', 'Magnesium (mg)', 'Potassium (mg)'
]

LIM_nutrients = [
    'Fatty acids, total saturated (g)', 'Added Sugar (g)', 'Sodium (mg)'
]

all_key_nutrients = NRF9_nutrients + LIM_nutrients

print("="*80)
print("PHÂN TÍCH DỮ LIỆU TOÀN DIỆN - NRF9.3 SCORING SYSTEM")
print("="*80)
print(f"Tổng số thực phẩm: {len(df):,}")
print(f"Tổng số cột: {len(df.columns)}")
print("="*80)


# ============================================================================
# MUST HAVE 1: DATA QUALITY ASSESSMENT
# ============================================================================
print("\n" + "="*80)
print("📋 MUST HAVE 1: DATA QUALITY ASSESSMENT")
print("="*80)

# 1.1 Duplicate Detection
print("\n1.1 KIỂM TRA DỮ LIỆU TRÙNG LẶP")
print("-" * 60)
duplicates_id = df.duplicated(subset=['ID']).sum()
duplicates_all = df.duplicated().sum()
print(f"Số bản ghi trùng ID: {duplicates_id}")
print(f"Số bản ghi trùng hoàn toàn: {duplicates_all}")

if duplicates_id > 0:
    print("⚠️ CẢNH BÁO: Phát hiện ID trùng lặp!")
    dup_ids = df[df.duplicated(subset=['ID'], keep=False)]['ID'].unique()
    print(f"Các ID trùng: {dup_ids[:5]}...")
else:
    print("✅ Không có ID trùng lặp")

# 1.2 Data Type Validation
print("\n1.2 KIỂM TRA KIỂU DỮ LIỆU")
print("-" * 60)
expected_types = {
    'ID': ['int64', 'int32'],
    'Energy (kcal)': ['int64', 'int32', 'float64'],
    'NRF9.3_Score': ['float64'],
    'Label_Text': ['object'],
    'Label_Value': ['int64', 'int32']
}

type_issues = []
for col, expected in expected_types.items():
    if col in df.columns:
        actual = str(df[col].dtype)
        if actual not in expected:
            type_issues.append(f"{col}: expected {expected}, got {actual}")

if type_issues:
    print("⚠️ Phát hiện kiểu dữ liệu không đúng:")
    for issue in type_issues:
        print(f"   - {issue}")
else:
    print("✅ Tất cả kiểu dữ liệu đúng chuẩn")

# 1.3 Range Validation (Negative Values)
print("\n1.3 KIỂM TRA GIÁ TRỊ BẤT THƯỜNG")
print("-" * 60)
negative_checks = {}
for col in all_key_nutrients + ['Energy (kcal)', 'NRF9.3_Score']:
    if col in df.columns:
        neg_count = (df[col] < 0).sum()
        if neg_count > 0:
            negative_checks[col] = neg_count

if negative_checks:
    print("⚠️ Phát hiện giá trị âm bất thường (ngoại trừ NRF9.3 Score có thể âm):")
    for col, count in negative_checks.items():
        if col != 'NRF9.3_Score': # NRF9.3 Score permitted to be negative
             pct = (count / len(df)) * 100
             print(f"   - {col}: {count} giá trị ({pct:.2f}%)")
else:
    print("✅ Không có giá trị âm bất thường (trong các cột dinh dưỡng)")

# Check zero values
zero_energy = (df['Energy (kcal)'] == 0).sum()
print(f"\n📊 Số thực phẩm có Energy = 0: {zero_energy} ({(zero_energy/len(df)*100):.2f}%)")

# 1.4 Consistency Check
print("\n1.4 KIỂM TRA TÍNH NHẤT QUÁN")
print("-" * 60)

# Check: Total Sugar >= Added Sugar
if 'Sugars, total\n(g)' in df.columns and 'Added Sugar (g)' in df.columns:
    invalid_sugar = df[df['Sugars, total\n(g)'] < df['Added Sugar (g)']]
    print(f"Số món có Total Sugar < Added Sugar: {len(invalid_sugar)}")
    if len(invalid_sugar) > 0:
        print("⚠️ Logic lỗi: Added Sugar không thể lớn hơn Total Sugar")
    else:
        print("✅ Logic nhất quán: Total Sugar >= Added Sugar")

# Check: Energy > 0 but all nutrients = 0 (suspicious)
nutrient_cols = all_key_nutrients
suspicious = df[(df['Energy (kcal)'] > 10) & 
                (df[[c for c in nutrient_cols if c in df.columns]].sum(axis=1) == 0)]
print(f"\nSố món có Energy > 10 nhưng tất cả nutrients = 0: {len(suspicious)}")


# ============================================================================
# MUST HAVE 2: LABEL DISTRIBUTION ANALYSIS
# ============================================================================
print("\n" + "="*80)
print("🏷️  MUST HAVE 2: LABEL DISTRIBUTION ANALYSIS")
print("="*80)

# 2.1 Class Distribution
print("\n2.1 PHÂN BỐ NHÃN (CLASS DISTRIBUTION)")
print("-" * 60)
label_dist = df['Label_Text'].value_counts()
label_pct = df['Label_Text'].value_counts(normalize=True) * 100

print("\nSố lượng:")
print(label_dist.to_string())
print("\nTỷ lệ (%):")
print(label_pct.round(2).to_string())

# Check class imbalance
max_pct = label_pct.max()
min_pct = label_pct.min()
imbalance_ratio = max_pct / min_pct
print(f"\n📊 Tỷ lệ mất cân bằng: {imbalance_ratio:.2f}:1")

if imbalance_ratio > 3:
    print("⚠️ CẢNH BÁO: Dữ liệu mất cân bằng nghiêm trọng!")
elif imbalance_ratio > 2:
    print("⚠️ Dữ liệu có mất cân bằng nhẹ")
else:
    print("✅ Dữ liệu cân bằng tốt")

# 2.2 Visualization
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Count plot
order = ['Bad', 'Medium', 'Good']
colors = ['#e74c3c', '#f39c12', '#2ecc71']
sns.countplot(data=df, x='Label_Text', order=order, palette=colors, ax=axes[0])
axes[0].set_title('Phân Bố Số Lượng Theo Nhãn', fontweight='bold', fontsize=12)
axes[0].set_xlabel('Nhãn')
axes[0].set_ylabel('Số Lượng')
for i, p in enumerate(axes[0].patches):
    height = p.get_height()
    axes[0].text(p.get_x() + p.get_width()/2., height + 50,
                f'{int(height)}\n({label_pct.get(order[i], 0):.1f}%)',
                ha='center', fontsize=10)

# Pie chart
if not label_pct.empty:
    axes[1].pie([label_pct.get(l, 0) for l in order], labels=order, autopct='%1.1f%%', 
            colors=colors, startangle=90, textprops={'fontsize': 11})
    axes[1].set_title('Tỷ Lệ Phân Bố Nhãn', fontweight='bold', fontsize=12)

plt.tight_layout()
plt.savefig('label_distribution.png', dpi=300, bbox_inches='tight')
plt.show()
print("\n💾 Đã lưu biểu đồ: label_distribution.png")


# ============================================================================
# MUST HAVE 3: STATISTICAL SIGNIFICANCE TESTING
# ============================================================================
print("\n" + "="*80)
print("📈 MUST HAVE 3: STATISTICAL SIGNIFICANCE TESTING")
print("="*80)

# 3.1 ANOVA
print("\n3.1 ANOVA TEST - So sánh NRF9.3 Score giữa 3 nhóm")
print("-" * 60)

groups = [
    df[df['Label_Text'] == 'Bad']['NRF9.3_Score'].dropna(),
    df[df['Label_Text'] == 'Medium']['NRF9.3_Score'].dropna(),
    df[df['Label_Text'] == 'Good']['NRF9.3_Score'].dropna()
]

if all(len(g) > 0 for g in groups):
    f_stat, p_value_anova = f_oneway(*groups)
    print(f"F-statistic: {f_stat:.4f}")
    print(f"P-value: {p_value_anova:.6f}")

    if p_value_anova < 0.05:
        print("✅ Kết luận: Có sự khác biệt có ý nghĩa thống kê (p < 0.05)")
    else:
        print("❌ Kết luận: KHÔNG có sự khác biệt (p >= 0.05)")
else:
    print("⚠️ Không đủ dữ liệu để chạy ANOVA")

# 3.2 Pairwise T-tests
print("\n3.2 PAIRWISE T-TESTS")
print("-" * 60)

pairs = [('Bad', 'Medium'), ('Medium', 'Good'), ('Bad', 'Good')]
t_test_results = []

for label1, label2 in pairs:
    group1 = df[df['Label_Text'] == label1]['NRF9.3_Score'].dropna()
    group2 = df[df['Label_Text'] == label2]['NRF9.3_Score'].dropna()
    
    if len(group1) > 1 and len(group2) > 1:
        t_stat, p_value = ttest_ind(group1, group2)
        
        # Effect size (Cohen's d)
        n1, n2 = len(group1), len(group2)
        var1, var2 = group1.var(), group2.var()
        pooled_se = np.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2))
        cohens_d = (group1.mean() - group2.mean()) / pooled_se
        
        t_test_results.append({
            'Comparison': f"{label1} vs {label2}",
            'p-value': p_value,
            "Cohen's d": cohens_d
        })

if t_test_results:
    print(pd.DataFrame(t_test_results).to_string(index=False))

# Visualization
fig, ax = plt.subplots(figsize=(10, 6))
sns.boxplot(data=df, x='Label_Text', y='NRF9.3_Score', order=order, palette=colors, ax=ax)
ax.set_title('Phân Bố Điểm NRF9.3 Theo Nhãn', fontweight='bold', fontsize=13)
plt.tight_layout()
plt.savefig('statistical_comparison.png', dpi=300, bbox_inches='tight')
plt.show()
print("\n💾 Đã lưu biểu đồ: statistical_comparison.png")


# ============================================================================
# MUST HAVE 4: CATEGORY PERFORMANCE
# ============================================================================
print("\n" + "="*80)
print("🍽️  MUST HAVE 4: CATEGORY PERFORMANCE")
print("="*80)

category_stats = df.groupby('WWEIA Category description')['NRF9.3_Score'].agg(['count', 'mean']).sort_values('mean', ascending=False)
print("\nTop 10 Danh Mục Điểm Cao Nhất:")
print(category_stats.head(10).to_string())

# Visualization
fig, ax = plt.subplots(figsize=(14, 8))
top15 = category_stats.head(15).sort_values('mean')
ax.barh(top15.index, top15['mean'], color='green', alpha=0.7)
ax.set_title('Top 15 Danh Mục Thực Phẩm CÓ ĐIỂM CAO NHẤT', fontweight='bold')
plt.tight_layout()
plt.savefig('category_performance.png', dpi=300, bbox_inches='tight')
plt.show()
print("\n💾 Đã lưu biểu đồ: category_performance.png")


# ============================================================================
# SHOULD HAVE 5: DISTRIBUTION & SKEWNESS
# ============================================================================
print("\n" + "="*80)
print("📊 SHOULD HAVE 5: DISTRIBUTION & SKEWNESS")
print("="*80)

col = 'NRF9.3_Score'
skew = df[col].skew()
kurt = df[col].kurtosis()
print(f"Skewness: {skew:.4f} ( >0: Lệch phải, <0: Lệch trái)")
print(f"Kurtosis: {kurt:.4f}")

# Q-Q Plot
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
stats.probplot(df[col].dropna(), dist="norm", plot=ax1)
ax1.set_title('Q-Q Plot')

sns.histplot(df[col], kde=True, ax=ax2, color='steelblue')
ax2.set_title('Histogram + KDE')
plt.tight_layout()
plt.savefig('distribution_analysis.png', dpi=300, bbox_inches='tight')
plt.show()
print("\n💾 Đã lưu biểu đồ: distribution_analysis.png")


# ============================================================================
# SHOULD HAVE 6: TOP/BOTTOM FOODS
# ============================================================================
print("\n" + "="*80)
print("🏆 SHOULD HAVE 6: TOP/BOTTOM FOODS")
print("="*80)

cols_show = ['DESCRIPTION', 'NRF9.3_Score', 'Label_Text']
print("\nTop 5 Thực Phẩm Tốt Nhất:")
print(df.nlargest(5, 'NRF9.3_Score')[cols_show].to_string(index=False))

print("\nTop 5 Thực Phẩm Tệ Nhất:")
print(df.nsmallest(5, 'NRF9.3_Score')[cols_show].to_string(index=False))


# ============================================================================
# SHOULD HAVE 7: NUTRIENT GAP ANALYSIS (COMPLETED)
# ============================================================================
print("\n" + "="*80)
print("🔍 SHOULD HAVE 7: NUTRIENT GAP ANALYSIS")
print("="*80)

# 7.1 Calc mean nutrient content by label
nutrient_by_label = df.groupby('Label_Text')[all_key_nutrients].mean()
# Reorder index if present
valid_labels = [l for l in ['Bad', 'Medium', 'Good'] if l in nutrient_by_label.index]
nutrient_by_label = nutrient_by_label.loc[valid_labels]

print("\nTrung bình dinh dưỡng theo nhóm:")
print(nutrient_by_label.round(2).T.to_string())

# 7.2 Gap Analysis (Percentage Difference)
if 'Good' in nutrient_by_label.index and 'Bad' in nutrient_by_label.index:
    print("\n\n7.2 PHÂN TÍCH KHOẢNG CÁCH DINH DƯỠNG (GAP ANALYSIS)")
    print("-" * 60)
    
    # Calculate % difference: (Good - Bad) / Bad * 100
    gap_good_bad = ((nutrient_by_label.loc['Good'] - nutrient_by_label.loc['Bad']) / nutrient_by_label.loc['Bad'].replace(0, 1)) * 100
    
    print("Khác biệt (%) giữa Good so với Bad (Dương = Good dư hơn, Âm = Good ít hơn):")
    gap_df = pd.DataFrame(gap_good_bad, columns=['% Difference'])
    print(gap_df.round(1).to_string())
    
    # Visualization
    fig, ax = plt.subplots(figsize=(12, 6))
    colors_gap = ['green' if x >= 0 else 'red' for x in gap_good_bad]
    gap_good_bad.plot(kind='bar', color=colors_gap, ax=ax)
    
    ax.set_title('Nutrient Gap Analysis: % Difference (Good vs Bad)', fontweight='bold')
    ax.set_ylabel('% Difference')
    ax.axhline(0, color='black', linewidth=0.8)
    
    # Format x-labels
    labels = [item.get_text().replace('\n', ' ')[:15] for item in ax.get_xticklabels()]
    ax.set_xticklabels(labels, rotation=45, ha='right')
    
    plt.tight_layout()
    plt.savefig('nutrient_gap.png', dpi=300, bbox_inches='tight')
    plt.show()
    print("\n💾 Đã lưu biểu đồ: nutrient_gap.png")
else:
    print("⚠️ Không đủ dữ liệu Good/Bad để so sánh Gap Analysis")


# ============================================================================
# SHOULD HAVE 8: SENSITIVITY ANALYSIS (ADDED)
# ============================================================================
print("\n" + "="*80)
print("⚠️ SHOULD HAVE 8: SENSITIVITY ANALYSIS")
print("="*80)

# Vary threshold from 50 to 100 to see how many foods qualify as 'Good'
thresholds = range(50, 105, 5)
good_counts = []

for t in thresholds:
    count = (df['NRF9.3_Score'] >= t).sum()
    good_counts.append(count)

plt.figure(figsize=(10, 6))
plt.plot(thresholds, good_counts, marker='o', linestyle='-', linewidth=2, color='purple')
plt.title('Sensitivity Analysis: Số lượng món "Good" thay đổi theo Ngưỡng điểm')
plt.xlabel('Ngưỡng điểm Good (Threshold)')
plt.ylabel('Số lượng món đạt chuẩn')
plt.grid(True)

# Annotate points
for i, count in enumerate(good_counts):
    plt.text(thresholds[i], count + (max(good_counts)*0.02), str(count), ha='center', fontsize=9)

plt.savefig('sensitivity_analysis.png', dpi=300, bbox_inches='tight')
plt.show()
print("\n💾 Đã lưu biểu đồ: sensitivity_analysis.png")

print("\n" + "="*80)
print("✅ HOÀN TẤT PHÂN TÍCH TOÀN DIỆN!")
print("="*80)
