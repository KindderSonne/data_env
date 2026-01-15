# Phân Tích và Đánh Giá Chất Lượng Dinh Dưỡng Thực Phẩm Dựa Trên Chỉ Số NRF9.3 và Machine Learning

**Analysis and Evaluation of Food Nutritional Quality Based on NRF9.3 Index and Machine Learning**

---

## Abstract

Nghiên cứu này trình bày một phương pháp phân loại chất lượng dinh dưỡng thực phẩm sử dụng chỉ số NRF9.3 (Nutrient Rich Foods Index 9.3) kết hợp với các kỹ thuật học máy. Chúng em sử dụng dữ liệu từ FNDDS 2017-2018 với 6,761 món ăn và 37 đặc trưng FPED để phân loại thực phẩm thành ba nhóm: Good, Medium, và Bad. Hai mô hình được huấn luyện và so sánh: Multinomial Logistic Regression và Random Forest Classifier. Kết quả cho thấy Random Forest đạt độ chính xác 79.3% trong khi Logistic Regression đạt khoảng 75%. Phân tích SHAP Values cho thấy các yếu tố như SOLID_FATS, ADD_SUGARS, và V_DRKGR có ảnh hưởng lớn nhất đến kết quả phân loại. Nghiên cứu cũng áp dụng các kỹ thuật phân tích tương quan (Pearson, Spearman) và giảm chiều dữ liệu (PCA) để khám phá cấu trúc dữ liệu.

**Keywords**: NRF9.3, Food Classification, Machine Learning, Random Forest, SHAP, Feature Importance

---

## 1. Introduction

Các bệnh mạn tính liên quan đến chế độ ăn uống như béo phì, tiểu đường type 2, và bệnh tim mạch đang gia tăng trên toàn cầu, khiến việc đánh giá chất lượng dinh dưỡng của thực phẩm trở thành nhu cầu cấp thiết. Chỉ số **NRF9.3 (Nutrient Rich Foods Index 9.3)** được phát triển bởi Drewnowski [1] như một công cụ khoa học để định lượng mật độ dinh dưỡng, cân bằng giữa 9 chất cần khuyến khích (protein, chất xơ, vitamin, khoáng chất) và 3 chất cần hạn chế (chất béo bão hòa, đường thêm, natri).

Nghiên cứu này nhằm xây dựng mô hình học máy để **tự động phân loại thực phẩm** thành ba nhóm (Good/Medium/Bad) dựa trên 37 đặc trưng FPED từ cơ sở dữ liệu FNDDS 2017-2018 với 6,761 món ăn. Chúng em huấn luyện và so sánh hai mô hình: **Multinomial Logistic Regression** và **Random Forest Classifier**, đồng thời áp dụng các kỹ thuật phân tích tương quan (Pearson, Spearman), giảm chiều dữ liệu (PCA), và giải thích mô hình bằng **SHAP Values** để xác định các yếu tố dinh dưỡng quan trọng nhất ảnh hưởng đến kết quả phân loại.

---

## 2. Related Work

### 2.1 NRF9.3 Index

Chỉ số NRF9.3 được đề xuất bởi Drewnowski (2005) với công thức:

$$NRF9.3 = \sum_{i=1}^{9} \frac{Nutrient_i}{DV_i} \times 100 - \sum_{j=1}^{3} \frac{LIM_j}{MRV_j} \times 100$$

Trong đó:
- 9 chất dinh dưỡng tích cực: Protein, Fiber, Vitamin A, C, E, Calcium, Iron, Magnesium, Potassium
- 3 chất cần hạn chế (LIM): Saturated Fat, Added Sugar, Sodium

### 2.2 Machine Learning for Food Classification

Các nghiên cứu trước đây đã sử dụng machine learning cho phân loại thực phẩm, tuy nhiên hầu hết tập trung vào nhận dạng hình ảnh. Nghiên cứu này tập trung vào phân loại dựa trên thành phần dinh dưỡng.

---

## 3. Methodology

### 3.1 Dataset

**Nguồn dữ liệu**: FNDDS 2017-2018 (Food and Nutrient Database for Dietary Studies) kết hợp với FPED (Food Patterns Equivalents Database).

| Thông số | Giá trị |
|----------|---------|
| Số lượng mẫu | 6,761 món ăn |
| Số features | 37 (FPED) |
| Số classes | 3 (Good, Medium, Bad) |
| Train/Test split | 80/20 |

### 3.2 Feature Engineering

#### 3.2.1 Chuẩn hóa per 100kcal

Để đảm bảo so sánh công bằng giữa các thực phẩm có năng lượng khác nhau, tất cả features được chuẩn hóa theo 100 kcal:

$$Feature_{scaled} = Feature_{raw} \times \frac{100}{Energy_{kcal}}$$

#### 3.2.2 Loại bỏ Multicollinearity

Các cột "TOTAL" (F_TOTAL, V_TOTAL, etc.) được loại bỏ để tránh đa cộng tuyến, giảm từ 37 xuống còn 29 features.

### 3.3 Feature Analysis

#### 3.3.1 Correlation Analysis

Sử dụng hai phương pháp:
- **Pearson Correlation**: Đo quan hệ tuyến tính
- **Spearman Correlation**: Đo quan hệ monotonic

Kết quả: Độ chênh lệch trung bình giữa Pearson và Spearman là 0.0484, cho thấy quan hệ chủ yếu là tuyến tính.

#### 3.3.2 PCA

Principal Component Analysis được áp dụng để giảm chiều và visualization:
- 21 components giữ 80% variance
- 24 components giữ 90% variance
- PC1 + PC2 giải thích 12.3% tổng phương sai

### 3.4 Classification Models

#### 3.4.1 Multinomial Logistic Regression

$$P(y=k|x) = \frac{e^{\beta_k^T x}}{\sum_{j=1}^{K} e^{\beta_j^T x}}$$

Tham số:
- Solver: LBFGS
- Multi-class: Multinomial
- Max iterations: 1000

#### 3.4.2 Random Forest Classifier

$$\hat{y} = \text{mode}\{h_t(x)\}_{t=1}^{T}$$

Tham số:
- n_estimators: 100
- max_depth: 10
- min_samples_split: 5
- min_samples_leaf: 2

### 3.5 Model Explanation (SHAP)

SHAP (SHapley Additive exPlanations) được sử dụng để giải thích mô hình:
- **TreeExplainer** cho Random Forest
- **LinearExplainer** cho Logistic Regression

---

## 4. Experiments

### 4.1 Experimental Setup

- **Environment**: Python 3.x, Scikit-learn, SHAP
- **Metrics**: Accuracy, Precision, Recall, F1-Score
- **Cross-validation**: 5-fold

### 4.2 Results

#### 4.2.1 Classification Performance

| Model | Accuracy | CV Mean ± Std |
|-------|----------|---------------|
| Logistic Regression | ~75% | - |
| Random Forest | 79.3% | - |

#### 4.2.2 Confusion Matrix

Random Forest cho thấy hiệu suất tốt hơn ở class "Medium" so với Logistic Regression.

#### 4.2.3 Feature Importance (SHAP)

**Top 5 Features ảnh hưởng đến phân loại "Bad":**
1. SOLID_FATS (mean |SHAP| = 1.9)
2. ADD_SUGARS (mean |SHAP| = 1.3)
3. G_REFINED (mean |SHAP| = 0.85)
4. OILS (mean |SHAP| = 0.75)
5. PF_MEAT (mean |SHAP| = 0.7)

**Top 5 Features ảnh hưởng đến phân loại "Good":**
1. V_DRKGR (Rau lá xanh đậm)
2. D_MILK (Sữa)
3. PF_SEAFD_LOW (Hải sản)
4. V_REDOR_OTHER (Rau củ đỏ/cam)
5. V_OTHER (Rau khác)

### 4.3 Model Comparison

| Tiêu chí | Logistic Regression | Random Forest |
|----------|---------------------|---------------|
| Accuracy | ~75% | 79.3% |
| Interpretability | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| Training time | Nhanh | Trung bình |
| SHAP support | LinearExplainer | TreeExplainer |

---

## 5. Discussion

### 5.1 Key Findings

1. **SOLID_FATS và ADD_SUGARS** là hai yếu tố quan trọng nhất phân biệt thực phẩm "Bad" với các nhóm khác, phù hợp với lý thuyết dinh dưỡng.

2. **Rau lá xanh đậm (V_DRKGR)** có tác động tích cực mạnh nhất đến phân loại "Good".

3. **PCA cho thấy** các features FPED khá độc lập, không có redundancy đáng kể.

4. **Hai models đồng ý** về top features quan trọng, cho thấy kết quả robust.

### 5.2 Limitations

- Dữ liệu chỉ từ FNDDS 2017-2018, có thể không đại diện cho tất cả thực phẩm
- Ngưỡng phân loại (10, 80) có thể cần điều chỉnh tùy mục đích
- Thiếu dữ liệu Vitamin D trong một số trường hợp

### 5.3 Future Work

- Thử nghiệm với các mô hình Deep Learning
- Mở rộng dữ liệu với thực phẩm từ các quốc gia khác
- Phát triển ứng dụng mobile để đánh giá thực phẩm real-time

---

## 6. Conclusion

Nghiên cứu này đã thành công trong việc:
1. Xây dựng pipeline phân loại thực phẩm dựa trên NRF9.3
2. So sánh hiệu suất Logistic Regression vs Random Forest
3. Sử dụng SHAP để giải thích mô hình
4. Xác định các yếu tố dinh dưỡng quan trọng nhất

Random Forest đạt accuracy 79.3%, cao hơn Logistic Regression. Phân tích SHAP cho thấy SOLID_FATS, ADD_SUGARS, và V_DRKGR là những features quan trọng nhất, phù hợp với kiến thức dinh dưỡng.

---

## References

[1] Drewnowski, A. (2005). Concept of a nutritious food: toward a nutrient density score. *American Journal of Clinical Nutrition*.

[2] USDA. (2020). Food and Nutrient Database for Dietary Studies 2017-2018.

[3] Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model predictions. *NeurIPS*.

[4] Breiman, L. (2001). Random forests. *Machine learning*, 45(1), 5-32.

---

## Appendix

### A. Feature List (29 FPED Features)

| Category | Features |
|----------|----------|
| Fruits | F_CITMLB, F_OTHER, F_JUICE |
| Vegetables | V_DRKGR, V_REDOR_TOMATO, V_REDOR_OTHER, V_STARCHY_POTATO, V_STARCHY_OTHER, V_OTHER, V_LEGUMES |
| Grains | G_WHOLE, G_REFINED |
| Protein | PF_MPS, PF_MEAT, PF_CUREDMEAT, PF_ORGAN, PF_POULT, PF_SEAFD_HI, PF_SEAFD_LOW, PF_EGGS, PF_SOY, PF_NUTSDS, PF_LEGUMES |
| Dairy | D_MILK, D_YOGURT, D_CHEESE |
| Fats/Sugars | OILS, SOLID_FATS, ADD_SUGARS, A_DRINKS |

### B. Daily Values for NRF9

| Nutrient | Daily Value |
|----------|-------------|
| Protein | 50g |
| Fiber | 28g |
| Vitamin A | 900 mcg RAE |
| Vitamin C | 90 mg |
| Vitamin E | 15 mg |
| Calcium | 1300 mg |
| Iron | 18 mg |
| Magnesium | 420 mg |
| Potassium | 4700 mg |

### C. Maximum Recommended Values for LIM

| Nutrient | MRV |
|----------|-----|
| Saturated Fat | 20g |
| Added Sugar | 50g |
| Sodium | 2300 mg |
