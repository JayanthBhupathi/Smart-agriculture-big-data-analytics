# Smart Agriculture Data Analytics Platform

A repository-ready starter implementation for Case Study 11.4: analyze agricultural observations using Hadoop HDFS, Hadoop Streaming MapReduce, and K-Means clustering.

## What it does

- Loads an agricultural CSV dataset supplied by the user (the dataset is not bundled).
- Uses Hadoop Streaming to aggregate production by crop.
- Uses scikit-learn K-Means to group observations using selected numeric soil, rainfall, climate, and yield columns.
- Writes cluster labels and evaluation metrics (silhouette score, Davies-Bouldin index, and inertia).
- Produces a cluster visualization when at least two numeric features are selected.

> **Important:** This package contains code and documentation, not a downloaded dataset or fabricated results. The dataset's column names vary by source. Inspect your CSV header and pass the appropriate column names to the scripts. Run the model before reporting scores.

## Project structure

```text
smart-agriculture-big-data-analytics/
├── dataset/                 # Put your downloaded CSV here (not committed)
├── src/
│   ├── crop_mapper.py
│   ├── crop_reducer.py
│   ├── prepare_data.py
│   └── train_kmeans.py
├── results/                 # MapReduce outputs
├── ml_results/              # Model, labels, metrics, chart
├── requirements.txt
└── .gitignore
```

## Requirements

- Hadoop 3.x with HDFS and YARN configured
- Hadoop Streaming JAR
- Python 3.10+
- Python packages in `requirements.txt`

Install Python dependencies:

```bash
python3 -m venv ml_env
source ml_env/bin/activate
pip install -r requirements.txt
```

## 1. Prepare your data

Place your CSV in `dataset/`. Inspect the header:

```bash
python -c "import pandas as pd; d=pd.read_csv('dataset/agriculture.csv', nrows=5); print(d.columns.tolist()); print(d.head())"
```

Create a cleaned CSV for ML. Supply the exact numeric feature column names from your dataset:

```bash
python src/prepare_data.py \
  --input dataset/agriculture.csv \
  --output dataset/agriculture_clean.csv \
  --features rainfall,soil_ph,soil_nitrogen,crop_yield
```

Replace those example feature names with real columns in your file. The script reports missing columns and removes rows missing selected features.

## 2. Run Hadoop MapReduce crop aggregation

The mapper/reducer expect a CSV with a header and columns named `crop` and `production`. If your dataset uses different names, rename those two columns in a prepared copy first.

```bash
hdfs dfs -mkdir -p /smart_agriculture/input
hdfs dfs -put -f dataset/agriculture.csv /smart_agriculture/input/

STREAMING_JAR=$(find "$HADOOP_HOME/share/hadoop/tools/lib" -name 'hadoop-streaming*.jar' | head -n 1)

hadoop jar "$STREAMING_JAR" \
  -files src/crop_mapper.py,src/crop_reducer.py \
  -mapper "python3 crop_mapper.py" \
  -reducer "python3 crop_reducer.py" \
  -input /smart_agriculture/input/agriculture.csv \
  -output /smart_agriculture/output_crop_production
```

View or download results:

```bash
hdfs dfs -cat /smart_agriculture/output_crop_production/part-*
hdfs dfs -getmerge /smart_agriculture/output_crop_production results/crop_production.txt
```

If the output directory already exists, remove it before rerunning:

```bash
hdfs dfs -rm -r /smart_agriculture/output_crop_production
```

## 3. Train K-Means

Use the same selected feature names as in preparation:

```bash
python src/train_kmeans.py \
  --input dataset/agriculture_clean.csv \
  --features rainfall,soil_ph,soil_nitrogen,crop_yield \
  --clusters 4 \
  --output-dir ml_results
```

Outputs:
- `ml_results/kmeans_model.joblib`
- `ml_results/clustered_observations.csv`
- `ml_results/evaluation_metrics.txt`
- `ml_results/clusters.png` (when at least two features are provided)

K-Means is unsupervised, so classification accuracy is not an appropriate metric. Report silhouette score (higher is generally better), Davies-Bouldin index (lower is generally better), and inertia (compare across values of K).

## Dataset guidance

Choose an agricultural CSV that actually contains the variables you plan to analyze. A crop production table alone may not include measured soil and rainfall features. If you combine crop statistics with soil/climate sources, document the join keys (for example, district and year) and units. Do not describe estimated or joined values as direct measurements unless the source supports that.

Potential starting points:
- India district-wise, season-wise crop production: https://data.gov.in/catalog/district-wise-season-wise-crop-production-statistics-0
- NASA POWER climate data: https://power.larc.nasa.gov/

Check the source's license, attribution requirements, date coverage, and column definitions before use.

## Reproducibility and reporting

Record:
- dataset title, source URL, download date, and license
- row count before/after cleaning
- feature columns and units
- missing-value handling and scaling
- chosen number of clusters and random seed
- actual evaluation metrics from `evaluation_metrics.txt`

Do not claim performance scores until you have run the scripts on your selected dataset.
