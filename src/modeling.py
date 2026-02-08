import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score


def build_driver_model(df, include_rep=False):
    df = df.copy()
    df["target"] = (df["outcome"] == "Won").astype(int)

    cat_cols = ["industry", "region", "product_type", "lead_source", "deal_stage"]
    if include_rep:
        cat_cols.append("sales_rep_id")
    num_cols = ["deal_amount", "sales_cycle_days"]

    X = df[cat_cols + num_cols]
    y = df["target"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

    preprocessor = ColumnTransformer(
        [
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
            ("num", StandardScaler(), num_cols),
        ]
    )

    model = LogisticRegression(max_iter=1000, solver="liblinear")

    clf = Pipeline([("prep", preprocessor), ("model", model)])

    clf.fit(X_train, y_train)
    preds = clf.predict(X_test)
    proba = clf.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, preds)
    auc = roc_auc_score(y_test, proba)

    feature_names = clf.named_steps["prep"].get_feature_names_out()
    coefs = clf.named_steps["model"].coef_[0]
    driver_df = pd.DataFrame({"feature": feature_names, "coef": coefs})
    driver_df["odds_ratio"] = np.exp(driver_df["coef"])
    driver_df["direction"] = np.where(driver_df["coef"] > 0, "positive", "negative")
    driver_df = driver_df.sort_values("coef", ascending=False)

    return driver_df, acc, auc, clf


def train_model(df, include_rep=False):
    cat_cols = ["industry", "region", "product_type", "lead_source", "deal_stage"]
    if include_rep:
        cat_cols.append("sales_rep_id")
    num_cols = ["deal_amount", "sales_cycle_days"]
    X = df[cat_cols + num_cols]
    y = (df["outcome"] == "Won").astype(int)
    preprocessor = ColumnTransformer(
        [
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
            ("num", StandardScaler(), num_cols),
        ]
    )
    model = LogisticRegression(max_iter=1000, solver="liblinear")
    clf = Pipeline([("prep", preprocessor), ("model", model)])
    clf.fit(X, y)
    return clf


def time_split_eval(df):
    df = df.copy()
    max_period = df["created_quarter"].max()
    train_df = df[df["created_quarter"] != max_period]
    test_df = df[df["created_quarter"] == max_period]
    if train_df.empty or test_df.empty:
        return None
    clf = train_model(train_df, include_rep=False)
    cat_cols = ["industry", "region", "product_type", "lead_source", "deal_stage"]
    num_cols = ["deal_amount", "sales_cycle_days"]
    X_test = test_df[cat_cols + num_cols]
    y_test = (test_df["outcome"] == "Won").astype(int)
    preds = clf.predict(X_test)
    proba = clf.predict_proba(X_test)[:, 1]
    acc = accuracy_score(y_test, preds)
    auc = roc_auc_score(y_test, proba)
    return {"period": max_period, "accuracy": acc, "roc_auc": auc, "test_size": len(test_df)}


def bootstrap_driver_stability(df, clf, cat_cols, num_cols, top_features, n_iter=50):
    stability = {feat: [] for feat in top_features}
    for i in range(n_iter):
        sample = df.sample(frac=1.0, replace=True, random_state=100 + i)
        X = sample[cat_cols + num_cols]
        y = (sample["outcome"] == "Won").astype(int)
        clf.fit(X, y)
        feature_names = clf.named_steps["prep"].get_feature_names_out()
        coefs = clf.named_steps["model"].coef_[0]
        coef_map = dict(zip(feature_names, coefs))
        for feat in top_features:
            stability[feat].append(np.sign(coef_map.get(feat, 0.0)))
    rows = []
    for feat, signs in stability.items():
        signs = np.array(signs)
        pos = float((signs > 0).mean())
        neg = float((signs < 0).mean())
        rows.append({"feature": feat, "pos_sign_rate": pos, "neg_sign_rate": neg, "n_iter": n_iter})
    return pd.DataFrame(rows)


def build_playbook_actions(driver_df):
    mappings = {
        "lead_source": "Lead source playbook (qualification + routing)",
        "industry": "Vertical playbook (messaging + proof points)",
        "region": "Regional playbook (localization + enablement)",
        "product_type": "Product positioning playbook",
        "deal_stage": "Stage-specific enablement playbook",
        "deal_amount": "Pricing/discount guidance",
        "sales_cycle_days": "Cycle-time intervention triggers",
    }

    rows = []
    for _, row in driver_df.iterrows():
        feat = row["feature"]
        if feat.startswith("cat__"):
            raw = feat.replace("cat__", "", 1)
            col = None
            val = None
            for candidate in ["lead_source", "industry", "region", "product_type", "deal_stage"]:
                if raw.startswith(candidate + "_"):
                    col = candidate
                    val = raw.replace(candidate + "_", "", 1)
                    break
            if col is None:
                continue
            action = mappings.get(col, "Investigate root cause")
            rows.append(
                {
                    "feature": feat,
                    "dimension": col,
                    "segment": val,
                    "direction": row["direction"],
                    "odds_ratio": row["odds_ratio"],
                    "recommended_playbook": action,
                }
            )
        elif feat.startswith("num__"):
            raw = feat.replace("num__", "", 1)
            action = mappings.get(raw, "Investigate root cause")
            rows.append(
                {
                    "feature": feat,
                    "dimension": raw,
                    "segment": "numeric",
                    "direction": row["direction"],
                    "odds_ratio": row["odds_ratio"],
                    "recommended_playbook": action,
                }
            )

    out = pd.DataFrame(rows)
    return out
