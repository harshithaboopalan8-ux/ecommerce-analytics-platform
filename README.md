# E-Commerce Sales Intelligence Platform + GenAI Query Assistant	

An end-to-end analytics project that goes from raw order data to a
GenAI assistant that can answer business questions in plain English —
built to show how SQL analysis and LLM tooling connect, not just that
I can use both separately.

**Key finding:** Using RFM segmentation (recency, frequency, monetary
value — see `sql/analysis_queries.sql`), a small "At-Risk High Value"
customer segment accounts for a disproportionate share of historical
revenue but has gone quiet recently — the highest-priority group for a
win-back campaign. Separately, late deliveries show a statistically
significant negative effect on review scores (t-test, `notebooks/`),
suggesting review complaints are more of a logistics problem than a
product-quality one.

## Why this project

Most analyst portfolios stop at SQL + a dashboard. This one goes one
step further: the written analysis findings are embedded into a FAISS
vector store and served through a RAG assistant, so you can literally
ask the project questions ("what customer segment should we prioritize
for retention?") and get an answer grounded in the actual analysis —
plus a text-to-SQL mode that turns a plain-English question into a
runnable query against the schema.

## What's deep vs. lean, on purpose

| Layer | Depth | Why |
|---|---|---|
| **SQL analysis** | Deep | `analysis_queries.sql` — window functions, CTEs, subqueries, joins, aggregations, each answering a real business question, not a syntax demo |
| **GenAI assistant** | Deep | RAG over analysis notes + text-to-SQL, the differentiator |
| **EDA / stats** | Lean, solid | One real hypothesis test (delivery delay → review score), outlier detection, and the exports the dashboard needs — no notebook sprawl |
| **BI dashboard** | Lean | Tableau workbook connected to `data/processed/` exports |
| **API/scraping, S3** | Small supporting scripts | A few hours each — proves the skill without pretending it's a major pipeline |

## Architecture

```
MySQL (raw schema) ──> SQL analysis (window fns, CTEs, RFM, cohorts)
       │                       │
       │                       ▼
       │              notebooks/ (EDA, stats test, exports)
       │                       │
       ▼                       ▼
etl/s3_upload.py       data/processed/ ──> Tableau / Excel dashboard
       │
       ▼
   S3 bucket

genai_assistant/analysis_notes.md ──> FAISS embeddings ──> RAG chatbot
sql/schema.sql ──────────────────────────────────────────> text-to-SQL

scraping_api/ ── small standalone scripts (exchange rates, market prices)
```

## Repo structure

```
ecommerce-analytics-platform/
├── sql/
│   ├── schema.sql              # normalized schema (3NF)
│   └── analysis_queries.sql    # the centerpiece — organized by technique
├── etl/
│   ├── generate_sample_data.py # synthetic data generator (swap for real Olist data)
│   ├── ingest_mysql.py         # loads CSVs into MySQL
│   └── s3_upload.py            # small script: processed data -> S3
├── scraping_api/
│   ├── fetch_exchange_rates.py # small script: REST API integration
│   └── scrape_prices.py        # small script: BeautifulSoup scraping
├── notebooks/
│   └── 01_eda_and_insights.ipynb
├── dashboards/                 # Tableau workbook / Excel pivot file
├── genai_assistant/
│   ├── analysis_notes.md       # RAG knowledge base
│   └── rag_chatbot.py          # RAG + text-to-SQL assistant
├── data/                       # raw/ and processed/ (gitignored beyond samples)
└── requirements.txt
```

## Setup

```bash
# 1. Generate sample data (or drop in the real Olist CSVs into data/raw/)
cd etl && python generate_sample_data.py --n_customers 2000 --n_orders 6000

# 2. Create schema and load data
mysql -u root -p < ../sql/schema.sql
python ingest_mysql.py --user root --password YOURPW

# 3. Run the analysis queries directly, or via the notebook
#    (sql/analysis_queries.sql can be run statement-by-statement in any client)

# 4. EDA notebook
cd ../notebooks && jupyter notebook 01_eda_and_insights.ipynb

# 5. GenAI assistant
cd ../genai_assistant
export ANTHROPIC_API_KEY=your_key
pip install -r ../requirements.txt
python rag_chatbot.py
```

## Tech stack

MySQL · Python (pandas, numpy, scipy, matplotlib, seaborn) · LangChain
· FAISS · Claude API · BeautifulSoup/requests · AWS S3 (boto3) ·
Tableau · Excel

## Dataset

Uses a synthetic generator matching the relational structure of the
[Olist Brazilian E-Commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
so it's easy to swap in the real data for a more authentic version of
the same analysis.

## Notes / next steps

- Swap synthetic data for real Olist CSVs for a stronger portfolio piece
- Tableau workbook (`dashboards/`) connects to `data/processed/` exports — https://public.tableau.com/app/profile/harshitha.boopalan/viz/E-CommerceSalesIntelligenceDashboard_17860480460630/E-CommerceSalesDashboard
- A 60–90 second demo clip of the RAG assistant answering a live question is worth adding here once recorded — recruiters watch a GIF far more often than they run the code
