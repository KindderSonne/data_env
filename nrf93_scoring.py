import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# --- Constants ---
DV_NRF9 = {
    'Protein (g)': 50,
    'Fiber, total dietary (g)': 28,
    'Vitamin A, RAE (mcg_RAE)': 900,
    'Vitamin C (mg)': 90,
    'Vitamin E (alpha-tocopherol) (mg)': 15,
    'Calcium (mg)': 1300,
    'Iron\n(mg)': 18,
    'Magnesium (mg)': 420,
    'Potassium (mg)': 4700
}

MRV_LIM_sugar50 = {
    'Fatty acids, total saturated (g)': 20,
    'Added Sugar (g)': 50,
    'Sodium (mg)': 2300
}

MRV_LIM_sugar70 = {
    'Fatty acids, total saturated (g)': 20,
    'Added Sugar (g)': 70,
    'Sodium (mg)': 2300
}

# --- Helper Functions ---

def calc_score_capped(amount, ref_value):
    """Calculates capped score (max 100)."""
    if pd.isna(amount) or ref_value == 0:
        return 0
    score = (amount / ref_value) * 100
    return min(score, 100)

def calc_score_uncapped(amount, ref_value):
    """Calculates uncapped score."""
    if pd.isna(amount) or ref_value == 0:
        return 0
    score = (amount / ref_value) * 100
    return score

def classify_fixed(score):
    """Classifies score into Good, Medium, Bad."""
    LOWER_LIMIT = 40
    UPPER_LIMIT = 80
    
    if score >= UPPER_LIMIT:
        return 'Good'
    elif score < LOWER_LIMIT:
        return 'Bad'
    else:
        return 'Medium'

# --- Core Scoring Function ---

def calculate_nrf_scores(df, mrv_lim, suffix):
    """
    Calculates NRF9.3 capped and uncapped scores and adds them to the DataFrame.
    
    Args:
        df: The DataFrame containing nutrient data.
        mrv_lim: Dictionary of Maximum Recommended Values for LIM nutrients.
        suffix: Suffix to append to new column names (e.g., '_sugar50').
        
    Returns:
        The modified DataFrame with new score columns.
    """
    df = df.copy()
    
    # 1. Calculate scores for NRF9 nutrients (Capped & Uncapped)
    nrf9_cols_capped = []
    nrf9_cols_uncapped = []
    
    for nutrient, dv in DV_NRF9.items():
        # Capped
        col_name_capped = f'{nutrient}_score_capped{suffix}'
        df[col_name_capped] = df[nutrient].apply(lambda x: calc_score_capped(x, dv))
        nrf9_cols_capped.append(col_name_capped)
        
        # Uncapped
        col_name_uncapped = f'{nutrient}_score_uncapped{suffix}'
        df[col_name_uncapped] = df[nutrient].apply(lambda x: calc_score_uncapped(x, dv))
        nrf9_cols_uncapped.append(col_name_uncapped)

    # 2. Calculate scores for LIM nutrients (Capped & Uncapped)
    lim_cols_capped = []
    lim_cols_uncapped = []
    
    # Pre-calculate Added Sugar in Grams (if column exists)
    added_sugar_col = 'ADD_SUGARS (tsp. eq.)'
    if added_sugar_col in df.columns:
        # 1 tsp eq added sugar approx 4.2 grams
        df['Added Sugar (g)'] = df[added_sugar_col] * 4.2
    else:
        print(f"Warning: '{added_sugar_col}' column not found. Sugar score might be inaccurate.")
        df['Added Sugar (g)'] = 0 # Or handle as error depending on strictness

    for nutrient, mrv in mrv_lim.items():
        # Handle Added Sugar mapping
        target_col = nutrient
        if nutrient == 'Added Sugar (g)':
             target_col = 'Added Sugar (g)' # Explicitly use our calculated column
        
        # Capped
        col_name_capped = f'{nutrient}_score_capped{suffix}'
        df[col_name_capped] = df[target_col].apply(lambda x: calc_score_capped(x, mrv))
        lim_cols_capped.append(col_name_capped)
        
        # Uncapped
        col_name_uncapped = f'{nutrient}_score_uncapped{suffix}'
        df[col_name_uncapped] = df[target_col].apply(lambda x: calc_score_uncapped(x, mrv))
        lim_cols_uncapped.append(col_name_uncapped)

    # 3. Calculate Final NRF9.3 Scores
    # Capped
    df[f'NRF9_capped{suffix}'] = df[nrf9_cols_capped].sum(axis=1)
    df[f'LIM_capped{suffix}'] = df[lim_cols_capped].sum(axis=1)
    df[f'NRF9.3_capped{suffix}'] = df[f'NRF9_capped{suffix}'] - df[f'LIM_capped{suffix}']
    
    # Uncapped
    df[f'NRF9_uncapped{suffix}'] = df[nrf9_cols_uncapped].sum(axis=1)
    df[f'LIM_uncapped{suffix}'] = df[lim_cols_uncapped].sum(axis=1)
    df[f'NRF9.3_uncapped{suffix}'] = df[f'NRF9_uncapped{suffix}'] - df[f'LIM_uncapped{suffix}']
    
    # 4. Classify
    df[f'Category_capped{suffix}'] = df[f'NRF9.3_capped{suffix}'].apply(classify_fixed)
    
    # 5. Label mapping for export
    label_mapping = {'Bad': 0, 'Medium': 1, 'Good': 2}
    df[f'label_classify_fixed{suffix}'] = df[f'Category_capped{suffix}'].map(label_mapping)

    return df

# --- Analysis & Visualization ---

def plot_distribution(df, col_capped, col_uncapped, title_suffix):
    """Plots histograms for capped and uncapped scores."""
    plt.figure(figsize=(12, 5))
    
    plt.subplot(1, 2, 1)
    sns.histplot(df[col_capped], bins=50, kde=True, color='skyblue')
    plt.title(f'Distribution of NRF9.3 Capped ({title_suffix})')
    plt.xlabel('Score')
    plt.ylabel('Frequency')
    plt.grid(axis='y', alpha=0.5)

    plt.subplot(1, 2, 2)
    sns.histplot(df[col_uncapped], bins=50, kde=True, color='salmon')
    plt.title(f'Distribution of NRF9.3 Uncapped ({title_suffix})')
    plt.xlabel('Score')
    plt.ylabel('Frequency')
    plt.grid(axis='y', alpha=0.5)
    
    plt.tight_layout()
    plt.show()

def analyze_results(df, suffix, mrv_lim_name):
    """Prints statistical summary and top foods."""
    capped_col = f'NRF9.3_capped{suffix}'
    uncapped_col = f'NRF9.3_uncapped{suffix}'
    
    print(f"\n{'='*60}")
    print(f"ANALYSIS RESULTS FOR: {mrv_lim_name}")
    print(f"{'='*60}")
    
    # Statistics
    print(f"\n📊 STATISTICS:")
    print(f"   Capped   - Mean: {df[capped_col].mean():.1f}, Median: {df[capped_col].median():.1f}, Std: {df[capped_col].std():.1f}")
    print(f"   Uncapped - Mean: {df[uncapped_col].mean():.1f}, Median: {df[uncapped_col].median():.1f}, Std: {df[uncapped_col].std():.1f}")
    
    # Classification Counts
    print(f"\n📈 CLASSIFICATION (Capped):")
    counts = df[f'Category_capped{suffix}'].value_counts()
    total = len(df)
    for cat in ['Good', 'Medium', 'Bad']:
        count = counts.get(cat, 0)
        pct = (count / total) * 100
        print(f"   • {cat:8s}: {count:5d} ({pct:5.1f}%)")
        
    # Top 10 Foods
    print(f"\n🏆 TOP 10 FOODS (Capped):")
    top10 = df.nlargest(10, capped_col)
    for i, (idx, row) in enumerate(top10.iterrows(), 1):
        desc = row.get('DESCRIPTION', 'N/A')
        if pd.isna(desc): desc = row.get('Main food description', 'N/A') # Fallback
        print(f"   {i:2d}. {desc[:50]:50s} | Score: {row[capped_col]:6.1f}")

    # Largest Differences
    df['diff'] = df[uncapped_col] - df[capped_col]
    print(f"\n⚡ LARGEST DIFFERENCES (Uncapped - Capped):")
    top_diff = df.nlargest(5, 'diff')
    for idx, row in top_diff.iterrows():
        desc = row.get('DESCRIPTION', 'N/A')
        if pd.isna(desc): desc = row.get('Main food description', 'N/A')
        print(f"   • {desc[:50]:50s} | Diff: +{row['diff']:6.1f} (C: {row[capped_col]:.1f}, U: {row[uncapped_col]:.1f})")
