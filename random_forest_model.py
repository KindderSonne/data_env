"""
Random Forest Classifier cho phân loại thực phẩm NRF9.3
So sánh với Ordinal Logistic Regression

Input: 37 FPED features
Output: Good/Medium/Bad classification
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# 1. LOAD DATA
# ============================================================================
print("=" * 70)
print("🌲 RANDOM FOREST CLASSIFIER - PHÂN LOẠI THỰC PHẨM NRF9.3")
print("=" * 70)

df = pd.read_csv('labeled_data_final.csv')
print(f"\n📊 Data Shape: {df.shape}")
print(f"📊 Phân phối labels:")
print(df['Label_Text'].value_counts())

# ============================================================================
# 2. CHUẨN BỊ FEATURES VÀ TARGET
# ============================================================================
print("\n" + "=" * 70)
print("📋 CHUẨN BỊ DỮ LIỆU")
print("=" * 70)

# Chọn các cột FPED làm features (37 features)
fped_cols = [c for c in df.columns if 'cup eq.' in c or 'oz. eq.' in c 
             or 'grams' in c or 'tsp. eq.' in c or 'drinks' in c]

# Loại bỏ các cột 'TOTAL' để tránh multicollinearity
fped_cols = [c for c in fped_cols if 'TOTAL' not in c]

print(f"✅ Số features được chọn: {len(fped_cols)}")

X = df[fped_cols]
y = df['Label_Value']  # 0=Bad, 1=Medium, 2=Good

# Chuẩn hóa features (tương tự như Ordinal Regression)
scaler = StandardScaler()
X_scaled = pd.DataFrame(scaler.fit_transform(X), columns=fped_cols, index=df.index)

# ============================================================================
# 3. TRAIN/TEST SPLIT
# ============================================================================
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42, stratify=y
)

print(f"✅ Train set: {len(X_train)} samples")
print(f"✅ Test set: {len(X_test)} samples")

# ============================================================================
# 4. TRAIN RANDOM FOREST
# ============================================================================
print("\n" + "=" * 70)
print("🌲 HUẤN LUYỆN RANDOM FOREST")
print("=" * 70)

rf_model = RandomForestClassifier(
    n_estimators=100,      # Số cây
    max_depth=10,          # Độ sâu tối đa
    min_samples_split=5,   # Số mẫu tối thiểu để split
    min_samples_leaf=2,    # Số mẫu tối thiểu ở leaf
    random_state=42,
    n_jobs=-1              # Dùng tất cả CPU cores
)

rf_model.fit(X_train, y_train)
print("✅ Huấn luyện hoàn tất!")

# ============================================================================
# 5. ĐÁNH GIÁ MÔ HÌNH
# ============================================================================
print("\n" + "=" * 70)
print("📈 ĐÁNH GIÁ HIỆU SUẤT")
print("=" * 70)

# Dự đoán
y_pred = rf_model.predict(X_test)
y_pred_proba = rf_model.predict_proba(X_test)

# Metrics
accuracy = accuracy_score(y_test, y_pred)
print(f"\n🎯 Accuracy: {accuracy:.4f} ({accuracy*100:.1f}%)")

# Classification Report
print("\n📊 Classification Report:")
print("-" * 60)
print(classification_report(y_test, y_pred, target_names=['Bad', 'Medium', 'Good']))

# Cross-Validation
cv_scores = cross_val_score(rf_model, X_scaled, y, cv=5, scoring='accuracy')
print(f"\n🔄 Cross-Validation (5-fold):")
print(f"   Mean Accuracy: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

# ============================================================================
# 6. CONFUSION MATRIX
# ============================================================================
print("\n" + "=" * 70)
print("📊 CONFUSION MATRIX")
print("=" * 70)

cm = confusion_matrix(y_test, y_pred)
plt.figure(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=['Bad', 'Medium', 'Good'],
            yticklabels=['Bad', 'Medium', 'Good'])
plt.xlabel('Predicted')
plt.ylabel('Actual')
plt.title('Random Forest - Confusion Matrix')
plt.tight_layout()
plt.savefig('rf_confusion_matrix.png', dpi=300)
plt.show()
print("💾 Đã lưu: rf_confusion_matrix.png")

# ============================================================================
# 7. FEATURE IMPORTANCE
# ============================================================================
print("\n" + "=" * 70)
print("🎯 FEATURE IMPORTANCE (Random Forest)")
print("=" * 70)

feature_importance = pd.DataFrame({
    'Feature': fped_cols,
    'Importance': rf_model.feature_importances_
}).sort_values('Importance', ascending=False)

print("\n📊 Top 15 Features quan trọng nhất:")
print("-" * 60)
for i, row in feature_importance.head(15).iterrows():
    bar = "█" * int(row['Importance'] * 100)
    print(f"{row['Feature'][:35]:35s} | {row['Importance']:.4f} | {bar}")

# Visualization
plt.figure(figsize=(12, 10))
top_20 = feature_importance.head(20)
colors = plt.cm.viridis(np.linspace(0, 0.8, len(top_20)))
plt.barh(range(len(top_20)), top_20['Importance'], color=colors)
plt.yticks(range(len(top_20)), top_20['Feature'])
plt.xlabel('Importance Score')
plt.title('Random Forest - Feature Importance (Top 20)', fontsize=14)
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig('rf_feature_importance.png', dpi=300)
plt.show()
print("💾 Đã lưu: rf_feature_importance.png")

# ============================================================================
# 8. DỰ ĐOÁN MẪU
# ============================================================================
print("\n" + "=" * 70)
print("🔮 DỰ ĐOÁN VÍ DỤ")
print("=" * 70)

# Chọn 5 samples ngẫu nhiên từ test set
sample_indices = np.random.choice(len(X_test), 5, replace=False)
labels = ['Bad', 'Medium', 'Good']

print("\n📋 Dự đoán cho 5 mẫu ngẫu nhiên:")
print("-" * 80)
print(f"{'#':<3} | {'Actual':<8} | {'Predicted':<10} | P(Bad) | P(Med) | P(Good) | Đúng?")
print("-" * 80)

for i, idx in enumerate(sample_indices):
    actual = labels[y_test.iloc[idx]]
    pred = labels[y_pred[idx]]
    proba = y_pred_proba[idx]
    correct = "✅" if actual == pred else "❌"
    print(f"{i+1:<3} | {actual:<8} | {pred:<10} | {proba[0]:.2f}  | {proba[1]:.2f}  | {proba[2]:.2f}   | {correct}")

# ============================================================================
# 9. SO SÁNH VỚI ORDINAL REGRESSION (Placeholder)
# ============================================================================
print("\n" + "=" * 70)
print("📊 SO SÁNH RANDOM FOREST vs ORDINAL REGRESSION")
print("=" * 70)
print("""
┌────────────────────┬───────────────────┬───────────────────┐
│ Metric             │ Ordinal Logistic  │ Random Forest     │
├────────────────────┼───────────────────┼───────────────────┤
│ Accuracy           │ (Chạy model.ipynb)│ {:.1f}%           │
├────────────────────┼───────────────────┼───────────────────┤
│ Tận dụng thứ tự    │ ✅ Có             │ ❌ Không          │
├────────────────────┼───────────────────┼───────────────────┤
│ Feature Insights   │ Odds Ratio        │ Feature Importance│
├────────────────────┼───────────────────┼───────────────────┤
│ Interpretability   │ ⭐⭐⭐⭐⭐           │ ⭐⭐⭐             │
└────────────────────┴───────────────────┴───────────────────┘
""".format(accuracy * 100))

# ============================================================================
# 10. LƯU KẾT QUẢ
# ============================================================================
print("\n" + "=" * 70)
print("💾 LƯU KẾT QUẢ")
print("=" * 70)

# Lưu Feature Importance
feature_importance.to_csv('rf_feature_importance.csv', index=False)
print("✅ Đã lưu: rf_feature_importance.csv")

# Lưu predictions
predictions_df = pd.DataFrame({
    'Actual': y_test.values,
    'Predicted': y_pred,
    'P_Bad': y_pred_proba[:, 0],
    'P_Medium': y_pred_proba[:, 1],
    'P_Good': y_pred_proba[:, 2]
})
predictions_df.to_csv('rf_predictions.csv', index=False)
print("✅ Đã lưu: rf_predictions.csv")

print("\n" + "=" * 70)
print("✅ HOÀN TẤT RANDOM FOREST CLASSIFIER!")
print("=" * 70)
