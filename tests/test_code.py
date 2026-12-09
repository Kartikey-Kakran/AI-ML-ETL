####### duckdb connect ######

import duckdb

con = duckdb.connect()

con.execute("""
create view surveys as 
select * from 
read_parquet('/Users/abcom/Downloads/my_work/CP data Duck DB/full_replica_data/*.parquet')
""")

df = con.execute("""
select * 
from surveys 
limit 5
""").df()

print(df)

schema = con.execute("""Describe surveys """).df()
print(schema)

##### ollama #####

import ollama

question = input("Ask a question: ")

prompt = f"""
You are a DuckDB SQL expert.

Table name: surveys

Table schema:
{schema.to_string(index=False)}

User question:
{question}

Instructions:
- Generate valid DuckDB SQL.
- Use only available columns.
- Generate only a SELECT query.
- Return only SQL without markdown.
- Do not modify any data.
"""

response = ollama.chat(
    model="qwen2.5-coder:3b",
    messages=[
        {
            "role": "user",
            "content": prompt
        }
    ],
    options={"temperature": 0}
)

sql = response["message"]["content"]

print("Generated SQL:")
print(sql)


#### ML #######


from sklearn.ensemble import IsolationForest

features = [
    "survey_count",
    "avg_survey_duration",
    "avg_qc_score",
    "avg_distance_travelled"
]

X = surveyor_df[features].dropna()

model = IsolationForest(
    n_estimators=100,
    contamination=0.05,
    random_state=42
)

surveyor_df.loc[X.index, "prediction"] = (
    model.fit_predict(X)
)

surveyor_df.loc[X.index, "anomaly_score"] = (
    model.decision_function(X)
)

anomalies = surveyor_df[
    surveyor_df["prediction"] == -1
]

print(anomalies)