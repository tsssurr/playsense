import os
import io
import csv
import sqlite3
import joblib
import pandas as pd
import numpy as np
from flask import (
    Flask, render_template, request, redirect,
    url_for, send_file, flash, session
)
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

app = Flask(__name__)
app.secret_key = "esrb-rating-secret-key-udayana-2026"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "model")
DB_DIR = os.path.join(BASE_DIR, "database")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "esrb_history.db")

# ==========================================
# LOAD MODELS & METADATA
# ==========================================
try:
    rf_model = joblib.load(os.path.join(MODEL_DIR, "random_forest_esrb_tuned.joblib"))
    c45_model = joblib.load(os.path.join(MODEL_DIR, "c45_esrb_tuned.joblib"))
    knn_model = joblib.load(os.path.join(MODEL_DIR, "knn_esrb_tuned.joblib"))
    feature_names = joblib.load(os.path.join(MODEL_DIR, "model_features.joblib"))
    print("Models and features loaded successfully.")
except Exception as e:
    print("Warning loading models:", e)
    rf_model, c45_model, knn_model, feature_names = None, None, None, []

# ESRB Rating metadata
ESRB_INFO = {
    "E": {
        "label": "Everyone",
        "desc": "Konten umumnya cocok untuk semua usia. Mungkin mengandung sedikit unsur kekerasan kartun atau fantasi, dan bahasa yang sangat ringan."
    },
    "ET": {
        "label": "Everyone 10+",
        "desc": "Cocok untuk usia 10 tahun ke atas. Mengandung sedikit lebih banyak animasi kekerasan, bahasa kasar ringan, atau tema sugestif minimal."
    },
    "T": {
        "label": "Teen (13+)",
        "desc": "Cocok untuk usia 13 tahun ke atas. Mengandung unsur kekerasan, humor vulgar, sedikit darah, tema perjudian simulasi, atau bahasa kasar menengah."
    },
    "M": {
        "label": "Mature 17+",
        "desc": "Hanya untuk usia 17 tahun ke atas. Mengandung kekerasan intens, darah nyata (blood & gore), tema seksual, atau penggunaan obat/alkohol kuat."
    }
}

# Grouped categories for the clean UI tabs
FEATURE_CATEGORIES = {
    "violence": {
        "label": "⚔️ Kekerasan & Fantasi",
        "features": [
            ("violence", "Violence (Kekerasan Umum)"),
            ("intense_violence", "Intense Violence (Kekerasan Intens)"),
            ("cartoon_violence", "Cartoon Violence (Kekerasan Kartun)"),
            ("fantasy_violence", "Fantasy Violence (Kekerasan Fantasi)"),
            ("mild_violence", "Mild Violence (Kekerasan Ringan)"),
            ("mild_cartoon_violence", "Mild Cartoon Violence"),
            ("mild_fantasy_violence", "Mild Fantasy Violence")
        ]
    },
    "blood": {
        "label": "🩸 Darah & Efek Luka",
        "features": [
            ("blood", "Blood (Darah)"),
            ("blood_and_gore", "Blood and Gore (Darah & Mutilasi)"),
            ("animated_blood", "Animated Blood (Darah Animasi)"),
            ("mild_blood", "Mild Blood (Darah Ringan)")
        ]
    },
    "language": {
        "label": "💬 Bahasa & Dialog",
        "features": [
            ("language", "Language (Bahasa Kasar)"),
            ("strong_janguage", "Strong Language (Bahasa Sangat Kasar)"),
            ("mild_language", "Mild Language (Bahasa Kasar Ringan)"),
            ("lyrics", "Lyrics (Lirik Lagu Kasar)"),
            ("mild_lyrics", "Mild Lyrics (Lirik Kasar Ringan)")
        ]
    },
    "mature": {
        "label": "🔞 Konten Dewasa & Seksual",
        "features": [
            ("sexual_content", "Sexual Content (Konten Seksual)"),
            ("strong_sexual_content", "Strong Sexual Content"),
            ("sexual_themes", "Sexual Themes (Tema Seksual)"),
            ("nudity", "Nudity (Ketelanjangan)"),
            ("partial_nudity", "Partial Nudity (Ketelanjangan Sebagian)"),
            ("suggestive_themes", "Suggestive Themes (Tema Sugestif)"),
            ("mild_suggestive_themes", "Mild Suggestive Themes"),
            ("mature_humor", "Mature Humor (Humor Dewasa)"),
            ("crude_humor", "Crude Humor (Humor Kasar)")
        ]
    },
    "substance": {
        "label": "🍺 Alkohol, Obat & Judi",
        "features": [
            ("alcohol_reference", "Alcohol Reference (Referensi Alkohol)"),
            ("use_of_alcohol", "Use of Alcohol (Penggunaan Alkohol)"),
            ("drug_reference", "Drug Reference (Referensi Obat Terlarang)"),
            ("use_of_drugs_and_alcohol", "Use of Drugs and Alcohol"),
            ("simulated_gambling", "Simulated Gambling (Simulasi Judi)")
        ]
    },
    "other": {
        "label": "✅ Lainnya",
        "features": [
            ("no_descriptors", "No Descriptors (Tanpa Peringatan Negatif)")
        ]
    }
}

# ==========================================
# SQLITE DATABASE HELPERS
# ==========================================
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        title TEXT,
        console INTEGER,
        selected_features TEXT,
        model_used TEXT,
        predicted_rating TEXT,
        confidence REAL
    )
    """)
    conn.commit()
    conn.close()

init_db()

# Global storage for batch download
latest_batch_df = None

# ==========================================
# ROUTES
# ==========================================

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/predict", methods=["GET", "POST"])
def predict():
    result = None
    form_data = {}

    if request.method == "POST":
        title = "Prediksi Rating"
        model_choice = request.form.get("model_choice", "rf")

        # Collect checked features
        selected_features = []
        feature_vector = {col: 0 for col in feature_names}

        for col in feature_names:
            if request.form.get(col) == "1":
                feature_vector[col] = 1
                selected_features.append(col)

        # Prepare DataFrame for prediction
        input_df = pd.DataFrame([feature_vector])[feature_names]

        # Model mapping
        models_map = {
            "rf": (rf_model, "Random Forest"),
            "c45": (c45_model, "C4.5 Decision Tree"),
            "knn": (knn_model, "K-Nearest Neighbor")
        }

        if model_choice in models_map:
            active_model, active_model_name = models_map[model_choice]
            pred = active_model.predict(input_df)[0]
            probs = active_model.predict_proba(input_df)[0]
            conf = float(np.max(probs) * 100)

            # Save to SQLite DB
            conn = get_db()
            c = conn.cursor()
            c.execute("""
            INSERT INTO predictions (title, console, selected_features, model_used, predicted_rating, confidence)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (title, 0, ", ".join(selected_features), active_model_name, pred, conf))
            conn.commit()
            conn.close()

            result = {
                "is_comparison": False,
                "title": title,
                "model_name": active_model_name,
                "predicted_rating": pred,
                "confidence": conf,
                "esrb_info": ESRB_INFO.get(pred, {"label": pred, "desc": ""}),
                "active_features": selected_features
            }
        else:
            # Multi-model comparison
            comp_results = []
            for key, (mdl, mdl_label) in models_map.items():
                p = mdl.predict(input_df)[0]
                pr = mdl.predict_proba(input_df)[0]
                cf = float(np.max(pr) * 100)
                comp_results.append({
                    "model_label": mdl_label,
                    "predicted_rating": p,
                    "confidence": cf,
                    "esrb_info": ESRB_INFO.get(p, {"label": p, "desc": ""})
                })

            # Save RF as main record
            rf_res = comp_results[0]
            conn = get_db()
            c = conn.cursor()
            c.execute("""
            INSERT INTO predictions (title, console, selected_features, model_used, predicted_rating, confidence)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (title, 0, ", ".join(selected_features), "Comparison (RF Selected)", rf_res["predicted_rating"], rf_res["confidence"]))
            conn.commit()
            conn.close()

            result = {
                "is_comparison": True,
                "title": title,
                "model_name": "Multi-Model Comparison",
                "comparison_results": comp_results,
                "active_features": selected_features
            }

        form_data = {
            "model_choice": model_choice,
            "features": selected_features
        }

    return render_template(
        "index.html",
        categories=FEATURE_CATEGORIES,
        result=result,
        form_data=form_data
    )


@app.route("/batch", methods=["GET", "POST"])
def batch():
    global latest_batch_df
    batch_results = None
    error = None
    used_model_label = None

    if request.method == "POST":
        if "csv_file" not in request.files:
            error = "Mohon pilih file CSV terlebih dahulu."
        else:
            file = request.files["csv_file"]
            if file.filename == "":
                error = "File tidak boleh kosong."
            elif not file.filename.endswith(".csv"):
                error = "Format file wajib berupa .csv"
            else:
                try:
                    df = pd.read_csv(file)
                    
                    # Ensure title column exists
                    if "title" not in df.columns:
                        df["title"] = [f"Game #{i+1}" for i in range(len(df))]

                    # Fill missing feature columns with 0
                    for col in feature_names:
                        if col not in df.columns:
                            df[col] = 0

                    X_batch = df[feature_names]
                    batch_model_code = request.form.get("batch_model", "rf")
                    
                    if batch_model_code == "c45":
                        selected_model = c45_model
                        used_model_label = "C4.5 Decision Tree"
                    elif batch_model_code == "knn":
                        selected_model = knn_model
                        used_model_label = "K-Nearest Neighbor"
                    else:
                        selected_model = rf_model
                        used_model_label = "Random Forest"

                    preds = selected_model.predict(X_batch)
                    df["PREDICTED_ESRB_RATING"] = preds
                    df["RATING_DESCRIPTION"] = df["PREDICTED_ESRB_RATING"].map(
                        lambda r: ESRB_INFO[r]["label"] if r in ESRB_INFO else r
                    )

                    latest_batch_df = df

                    batch_results = []
                    for _, row in df.iterrows():
                        batch_results.append({
                            "title": row.get("title", "Untitled"),
                            "predicted_rating": row["PREDICTED_ESRB_RATING"],
                            "rating_desc": row["RATING_DESCRIPTION"]
                        })

                except Exception as e:
                    error = f"Gagal memproses file CSV: {str(e)}"

    return render_template(
        "batch.html",
        batch_results=batch_results,
        error=error,
        used_model_label=used_model_label
    )


@app.route("/download-sample-csv")
def download_sample_csv():
    test_csv_path = os.path.join(MODEL_DIR, "test_esrb.csv")
    test_df = pd.read_csv(test_csv_path)
    sample_df = test_df.drop(columns=["console", "esrb_rating"]).head(20)
    
    buffer = io.BytesIO()
    sample_df.to_csv(buffer, index=False)
    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name="sample_game_features.csv",
        mimetype="text/csv"
    )


@app.route("/download-batch-result")
def download_batch_result():
    global latest_batch_df
    if latest_batch_df is None:
        return redirect(url_for("batch"))

    buffer = io.BytesIO()
    latest_batch_df.to_csv(buffer, index=False)
    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name="esrb_batch_prediction_results.csv",
        mimetype="text/csv"
    )


@app.route("/evaluation")
def evaluation():
    # Pre-calculated test set confusion matrices from 500 test samples
    test_csv_path = os.path.join(MODEL_DIR, "test_esrb.csv")
    test_df = pd.read_csv(test_csv_path)
    X_test = test_df.drop(columns=["title", "console", "esrb_rating"])
    y_true = test_df["esrb_rating"]
    labels = ["E", "ET", "M", "T"]

    rf_preds = rf_model.predict(X_test)
    c45_preds = c45_model.predict(X_test)
    knn_preds = knn_model.predict(X_test)

    accuracies = {
        "rf": float(accuracy_score(y_true, rf_preds)),
        "c45": float(accuracy_score(y_true, c45_preds)),
        "knn": float(accuracy_score(y_true, knn_preds)),
    }

    reports = {
        "rf": classification_report(y_true, rf_preds, labels=labels, output_dict=True),
        "c45": classification_report(y_true, c45_preds, labels=labels, output_dict=True),
        "knn": classification_report(y_true, knn_preds, labels=labels, output_dict=True),
    }

    cm_rf = confusion_matrix(y_true, rf_preds, labels=labels).tolist()
    cm_c45 = confusion_matrix(y_true, c45_preds, labels=labels).tolist()
    cm_knn = confusion_matrix(y_true, knn_preds, labels=labels).tolist()

    confusion_matrices = {
        "rf": {"title": "Random Forest", "matrix": cm_rf},
        "c45": {"title": "C4.5 Decision Tree", "matrix": cm_c45},
        "knn": {"title": "K-Nearest Neighbor", "matrix": cm_knn}
    }

    dist_labels = ["T", "E", "ET", "M"]
    distribution_data = {
        "labels": dist_labels,
        "actual": [int((y_true == lbl).sum()) for lbl in dist_labels],
        "rf": [int((rf_preds == lbl).sum()) for lbl in dist_labels],
        "knn": [int((knn_preds == lbl).sum()) for lbl in dist_labels],
        "c45": [int((c45_preds == lbl).sum()) for lbl in dist_labels]
    }

    return render_template(
        "evaluation.html",
        confusion_matrices=confusion_matrices,
        distribution_data=distribution_data,
        accuracies=accuracies,
        reports=reports
    )


@app.route("/history")
def history():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM predictions ORDER BY timestamp DESC")
    rows = c.fetchall()
    conn.close()
    return render_template("history.html", history_records=rows)


@app.route("/history/clear", methods=["POST"])
def clear_history():
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM predictions")
    conn.commit()
    conn.close()
    return redirect(url_for("history"))


@app.route("/history/export")
def export_history():
    conn = get_db()
    df = pd.read_sql_query(
        "SELECT id, timestamp, selected_features, model_used, predicted_rating, confidence FROM predictions ORDER BY timestamp DESC",
        conn
    )
    conn.close()

    buffer = io.BytesIO()
    df.to_csv(buffer, index=False)
    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name="esrb_prediction_history.csv",
        mimetype="text/csv"
    )


@app.route("/dataset")
def dataset_view():
    return redirect(url_for("landing"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
