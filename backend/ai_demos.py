from __future__ import annotations

from typing import Any

AI_SUBJECTS: list[dict[str, Any]] = [
    {
        "id": "filtering_ranking",
        "name": "Cognitive Filtering & Ranking",
        "description": "Filter rows with natural-language conditions and rerank results by semantic relevance.",
        "accent": "#2563eb",
    },
    {
        "id": "generation_summarization",
        "name": "Text Generation & Summarization",
        "description": "Generate advisories, playbooks, and concise single-row or grouped multi-row summaries inside SQL.",
        "accent": "#10b981",
    },
    {
        "id": "classification_extraction",
        "name": "Classification, Sentiment & Extraction",
        "description": "Categorize text into labels, score emotional tone, and extract structured JSON schemas.",
        "accent": "#f59e0b",
    },
    {
        "id": "embeddings_search",
        "name": "Vector Embeddings & Semantic Search",
        "description": "Generate dense vector embeddings in-database for cosine similarity and semantic search.",
        "accent": "#8b5cf6",
    },
]

AI_FUNCTION_CATALOG: list[dict[str, Any]] = [
    {
        "id": "ai_if",
        "subject_id": "filtering_ranking",
        "name": "ai.if()",
        "short_explanation": "Filter rows using English",
        "docs_anchor": "https://docs.cloud.google.com/alloydb/docs/ai/ai-query-engine-landing",
        "tagline": "Natural-language boolean filtering directly inside SQL WHERE clauses",
        "how_it_works": "Evaluates a semantic condition written in plain English against row values using Gemini, returning TRUE or FALSE without rigid keyword regexes.",
        "why_customers_care": "Eliminates brittle LIKE/regex rules and avoids ETL pipelines just to filter unstructured text by intent, nuance, or risk.",
        "accent": "#2563eb",
    },
    {
        "id": "ai_rank",
        "subject_id": "filtering_ranking",
        "name": "ai.rank()",
        "short_explanation": "Rerank results by relevance",
        "docs_anchor": "https://docs.cloud.google.com/alloydb/docs/ai/ai-query-engine-landing",
        "tagline": "Context-aware ranking and prioritization in SQL ORDER BY clauses",
        "how_it_works": "Scores and re-orders candidate rows against rich natural-language prioritization criteria, surfacing the highest-impact records first.",
        "why_customers_care": "Turns basic SQL or vector search results into precision-ranked priority queues for analysts, operators, and end users.",
        "accent": "#3b82f6",
    },
    {
        "id": "ai_generate",
        "subject_id": "generation_summarization",
        "name": "ai.generate()",
        "short_explanation": "Generate text from rows",
        "docs_anchor": "https://docs.cloud.google.com/alloydb/docs/ai/ai-query-engine-landing",
        "tagline": "Generate executive briefs, alerts, and playbooks directly in SQL",
        "how_it_works": "Combines structured columns and unstructured text into a prompt sent from AlloyDB to Gemini, returning generated text right in the result set.",
        "why_customers_care": "Keeps sensitive operational data inside the database security perimeter while automating actionable response playbooks.",
        "accent": "#10b981",
    },
    {
        "id": "ai_summarize",
        "subject_id": "generation_summarization",
        "name": "ai.summarize()",
        "short_explanation": "Condense long text records",
        "docs_anchor": "https://docs.cloud.google.com/alloydb/docs/ai/ai-query-engine-landing",
        "tagline": "Distill verbose individual reports, memos, or logs into crisp summaries",
        "how_it_works": "Condenses lengthy text columns row-by-row into essential takeaways using AlloyDB's integrated foundation model.",
        "why_customers_care": "Reduces cognitive overload for on-call engineers, fraud investigators, and SOC analysts reviewing verbose records.",
        "accent": "#14b8a6",
    },
    {
        "id": "ai_agg_summarize",
        "subject_id": "generation_summarization",
        "name": "ai.agg_summarize()",
        "short_explanation": "Summarize across multiple rows",
        "docs_anchor": "https://docs.cloud.google.com/alloydb/docs/ai/ai-query-engine-landing",
        "tagline": "Aggregate and summarize multiple rows per GROUP BY bucket",
        "how_it_works": "Acts as a native PostgreSQL cognitive aggregate function—combining multiple grouped rows into one cohesive executive summary per category, region, or asset.",
        "why_customers_care": "Replaces multi-step Python aggregation jobs with a single SQL GROUP BY query for instant shift handovers and rollups.",
        "accent": "#059669",
    },
    {
        "id": "ai_classify",
        "subject_id": "classification_extraction",
        "name": "ai.classify()",
        "short_explanation": "Tag text into categories",
        "docs_anchor": "https://docs.cloud.google.com/alloydb/docs/ai/ai-query-engine-landing",
        "tagline": "Categorize unstructured text into predefined labels with smart batching",
        "how_it_works": "Maps free-form messages, logs, or memos into a fixed array of business categories, accelerated by AlloyDB's smart batching engine.",
        "why_customers_care": "Instantly turns unstructured operational streams into clean dimensions ready for GROUP BY analytics and dashboards.",
        "accent": "#f59e0b",
    },
    {
        "id": "ai_extract",
        "subject_id": "classification_extraction",
        "name": "ai.extract()",
        "short_explanation": "Extract structured JSON fields",
        "docs_anchor": "https://docs.cloud.google.com/alloydb/docs/ai/ai-query-engine-landing",
        "tagline": "Extract typed JSON fields from messy logs, memos, and reports",
        "how_it_works": "Parses unstructured text against a target JSON output_schema and returns structured attributes directly inside your SELECT query.",
        "why_customers_care": "Replaces fragile custom parsers with schema-guided extraction for downstream analytics, alerting, and compliance.",
        "accent": "#06b6d4",
    },
    {
        "id": "ai_analyze_sentiment",
        "subject_id": "classification_extraction",
        "name": "ai.analyze_sentiment()",
        "short_explanation": "Detect positive or negative tone",
        "docs_anchor": "https://docs.cloud.google.com/alloydb/docs/ai/ai-query-engine-landing",
        "tagline": "Score emotional tone and urgency directly inside SQL queries",
        "how_it_works": "Evaluates unstructured text to classify sentiment (positive, neutral, negative) natively inside AlloyDB without external NLP APIs.",
        "why_customers_care": "Surfaces frustrated players, panicked alerts, or hostile communications in real time for proactive intervention.",
        "accent": "#ec4899",
    },
    {
        "id": "ai_embedding",
        "subject_id": "embeddings_search",
        "name": "ai.embedding()",
        "short_explanation": "Create 768d text vectors",
        "docs_anchor": "https://docs.cloud.google.com/alloydb/docs/ai/ai-query-engine-landing",
        "tagline": "Generate 768-dimensional Vertex AI text-embedding-005 vectors in SQL",
        "how_it_works": "Converts text rows and search queries into 768-dimensional dense vectors using text-embedding-005 so pgvector can rank cosine similarity (<=>).",
        "why_customers_care": "Powers high-speed semantic search, duplicate incident matching, and RAG directly inside AlloyDB without a separate vector database.",
        "accent": "#8b5cf6",
    },
    {
        "id": "ai_text_embedding",
        "subject_id": "embeddings_search",
        "name": "ai.text_embedding()",
        "short_explanation": "Create Gemini semantic vectors",
        "docs_anchor": "https://docs.cloud.google.com/alloydb/docs/ai/ai-query-engine-landing",
        "tagline": "Generate next-gen Gemini multimodal-compatible embeddings in SQL",
        "how_it_works": "Uses gemini-embedding-2 inside AlloyDB to produce high-precision semantic embeddings with optional dimension sizing for unified multimodal search.",
        "why_customers_care": "Enables state-of-the-art semantic retrieval across text and multimodal assets directly from operational PostgreSQL tables.",
        "accent": "#6366f1",
    },
]


# 2 verified, subquery-bounded examples per AI function per use case (4 x 10 x 2 = 80 demos)
AI_DEMOS: dict[str, dict[str, list[dict[str, Any]]]] = {
    # =========================================================================
    # 1. GLOBAL IOT WEATHER NETWORK (atmos_pulse_global)
    # =========================================================================
    "iot_weather": {
        "ai_if": [
            {
                "title": "Example 1: Detect Life-Safety Weather Hazards",
                "customer_pitch": "Show customers how ai.if() filters raw IoT field reports by safety intent—catching flash floods, icing, and wildfire smoke without maintaining giant keyword lists.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT t.reading_id, s.city, s.country, t.temp_c, t.wind_kph, t.air_quality_index, t.sensor_report
    FROM weather_telemetry t
    JOIN weather_stations s ON t.station_id = s.station_id
    ORDER BY t.recorded_at DESC
    LIMIT 12
)
SELECT reading_id, city, country, temp_c, wind_kph, air_quality_index, sensor_report
FROM recent
WHERE ai.if(
    prompt => 'Does this weather report indicate an immediate safety hazard, severe storm, or dangerous air quality? Report: ' || sensor_report
);""",
            },
            {
                "title": "Example 2: Isolate Suspected Sensor Hardware Faults",
                "customer_pitch": "Demonstrate using ai.if() for predictive IoT maintenance—separating faulty or drifting hardware probes from genuine weather events.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT t.reading_id, s.city, t.humidity_pct, t.pressure_hpa, t.sensor_report
    FROM weather_telemetry t
    JOIN weather_stations s ON t.station_id = s.station_id
    ORDER BY t.recorded_at DESC
    LIMIT 12
)
SELECT reading_id, city, humidity_pct, pressure_hpa, sensor_report
FROM recent
WHERE ai.if(
    prompt => 'Does this field report suggest sensor drift, calibration error, or equipment icing requiring maintenance dispatch? Report: ' || sensor_report
);""",
            },
        ],
        "ai_rank": [
            {
                "title": "Example 1: Prioritize Aviation & Grid Dispatch Alerts",
                "customer_pitch": "Explain how ai.rank() re-orders live telemetry by operational urgency—putting icing, lightning, and low-visibility aviation hazards at the top.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT t.reading_id, s.city, t.wind_kph, t.pressure_hpa, t.sensor_report
    FROM weather_telemetry t
    JOIN weather_stations s ON t.station_id = s.station_id
    ORDER BY t.recorded_at DESC
    LIMIT 10
)
SELECT
    reading_id,
    city,
    wind_kph,
    pressure_hpa,
    sensor_report,
    ai.rank(
        prompt => 'Rank by highest urgency for aviation safety and electrical grid storm response: ' || sensor_report
    ) AS urgency_score
FROM recent
ORDER BY urgency_score DESC;""",
            },
            {
                "title": "Example 2: Rank Public Health & Outdoor Crew Risk",
                "customer_pitch": "Show how the exact same table can be reranked for a different persona—prioritizing heatstroke and PM2.5 smoke exposure for municipal health teams.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT t.reading_id, s.city, t.temp_c, t.air_quality_index, t.sensor_report
    FROM weather_telemetry t
    JOIN weather_stations s ON t.station_id = s.station_id
    ORDER BY t.recorded_at DESC
    LIMIT 10
)
SELECT
    reading_id,
    city,
    temp_c,
    air_quality_index,
    sensor_report,
    ai.rank(
        prompt => 'Rank by highest public health risk for outdoor workers (extreme heat, wildfire smoke, poor air quality): Temp ' ||
                  temp_c || 'C, AQI ' || air_quality_index || ', Report: ' || sensor_report
    ) AS health_risk_score
FROM recent
ORDER BY health_risk_score DESC;""",
            },
        ],
        "ai_generate": [
            {
                "title": "Example 1: Draft Automated Public Weather Advisories",
                "customer_pitch": "Demonstrate turning multi-sensor telemetry into concise, human-ready public advisories right inside SQL—zero external microservices.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT s.city, t.temp_c, t.wind_kph, t.air_quality_index, t.sensor_report
    FROM weather_telemetry t
    JOIN weather_stations s ON t.station_id = s.station_id
    ORDER BY t.recorded_at DESC
    LIMIT 5
)
SELECT
    city,
    temp_c,
    wind_kph,
    air_quality_index,
    ai.generate(
        prompt => 'Write a concise 1-sentence public safety weather advisory for ' || city ||
                  ' given Temp=' || temp_c || 'C, Wind=' || wind_kph || ' kph, AQI=' || air_quality_index ||
                  ', Report: ' || sensor_report
    ) AS public_advisory
FROM recent;""",
            },
            {
                "title": "Example 2: Generate Field Technician Dispatch Instructions",
                "customer_pitch": "Show AlloyDB generating operational checklists for field engineers based on live atmospheric conditions and sensor notes.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT t.reading_id, s.station_id, s.city, s.climate_zone, t.sensor_report
    FROM weather_telemetry t
    JOIN weather_stations s ON t.station_id = s.station_id
    ORDER BY t.recorded_at DESC
    LIMIT 5
)
SELECT
    reading_id,
    city,
    climate_zone,
    ai.generate(
        prompt => 'Write a brief 2-step technician action checklist for station ' || station_id ||
                  ' in ' || city || ' based on report: ' || sensor_report
    ) AS dispatch_checklist
FROM recent;""",
            },
        ],
        "ai_summarize": [
            {
                "title": "Example 1: Condense Station Field Reports into 1-Liners",
                "customer_pitch": "Show how ai.summarize() distills verbose technical station notes into crisp status lines for mobile operator dashboards.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT t.reading_id, s.city, t.sensor_report
    FROM weather_telemetry t
    JOIN weather_stations s ON t.station_id = s.station_id
    ORDER BY t.recorded_at DESC
    LIMIT 5
)
SELECT
    reading_id,
    city,
    sensor_report,
    ai.summarize(input => sensor_report) AS short_summary
FROM recent;""",
            },
            {
                "title": "Example 2: Summarize Combined Telemetry & Narrative",
                "customer_pitch": "Combine structured sensor metrics with free-text reports so ai.summarize() produces a single unified condition digest per reading.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT t.reading_id, s.city, s.country, t.temp_c, t.humidity_pct, t.wind_kph, t.air_quality_index, t.sensor_report
    FROM weather_telemetry t
    JOIN weather_stations s ON t.station_id = s.station_id
    ORDER BY t.recorded_at DESC
    LIMIT 5
)
SELECT
    reading_id,
    city,
    ai.summarize(
        input => 'Station ' || city || ' (' || country || '): Temp ' || temp_c || 'C, Humidity ' ||
                 humidity_pct || '%, Wind ' || wind_kph || ' kph, AQI ' || air_quality_index ||
                 '. Notes: ' || sensor_report
    ) AS unified_digest
FROM recent;""",
            },
        ],
        "ai_agg_summarize": [
            {
                "title": "Example 1: Regional Weather Briefing via ai.agg_summarize()",
                "customer_pitch": "Highlight native SQL GROUP BY + ai.agg_summarize() producing an instant regional weather executive briefing across multiple stations in one query.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT s.region, s.city || ': ' || t.sensor_report AS station_note
    FROM (
        SELECT station_id, sensor_report
        FROM weather_telemetry
        ORDER BY recorded_at DESC
        LIMIT 16
    ) t
    JOIN weather_stations s ON t.station_id = s.station_id
)
SELECT
    region,
    COUNT(*) AS readings_analyzed,
    ai.agg_summarize(station_note) AS regional_briefing
FROM recent
GROUP BY region;""",
            },
            {
                "title": "Example 2: Climate Zone Condition Rollup with Custom Instructions",
                "customer_pitch": "Pass additional_instructions directly into ai.agg_summarize() to tailor the grouped summary for grid operations.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT s.climate_zone, t.temp_c, s.city || ' (' || t.temp_c || 'C): ' || t.sensor_report AS note
    FROM (
        SELECT station_id, temp_c, sensor_report
        FROM weather_telemetry
        ORDER BY recorded_at DESC
        LIMIT 16
    ) t
    JOIN weather_stations s ON t.station_id = s.station_id
)
SELECT
    climate_zone,
    COUNT(*) AS station_reports,
    ROUND(AVG(temp_c), 1) AS avg_temp_c,
    ai.agg_summarize(note, 'Summarize in 1 crisp sentence focusing on weather hazards.') AS climate_zone_summary
FROM recent
GROUP BY climate_zone
LIMIT 4;""",
            },
        ],
        "ai_classify": [
            {
                "title": "Example 1: Classify Sensor Events into Operational Buckets",
                "customer_pitch": "Highlight smart batching acceleration: classify free-text station reports into clean operational categories ready for GROUP BY charts.",
                "viz_hint": "bar",
                "sql": """WITH recent AS (
    SELECT sensor_report, wind_kph
    FROM weather_telemetry
    ORDER BY recorded_at DESC
    LIMIT 12
)
SELECT
    ai.classify(
        input => sensor_report,
        categories => ARRAY['Normal Operations', 'Severe Storm', 'Air Quality Hazard', 'Equipment Maintenance']
    ) AS event_category,
    COUNT(*) AS reading_count,
    ROUND(AVG(wind_kph), 1) AS avg_wind_kph
FROM recent
GROUP BY 1
ORDER BY reading_count DESC;""",
            },
            {
                "title": "Example 2: Tag Aviation Flight Impact Severity",
                "customer_pitch": "Classify live station reports into aviation dispatch impact tiers (Clear, Caution, Ground Stop) directly inside SQL.",
                "viz_hint": "bar",
                "sql": """WITH recent AS (
    SELECT wind_kph, sensor_report
    FROM weather_telemetry
    ORDER BY recorded_at DESC
    LIMIT 12
)
SELECT
    ai.classify(
        input => 'Wind ' || wind_kph || ' kph, Report: ' || sensor_report,
        categories => ARRAY['Clear for Flight', 'Advisory / Caution', 'Severe Delay / Ground Stop']
    ) AS aviation_status,
    COUNT(*) AS station_count
FROM recent
GROUP BY 1
ORDER BY station_count DESC;""",
            },
        ],
        "ai_extract": [
            {
                "title": "Example 1: Extract Structured Hazard Entities into JSON",
                "customer_pitch": "Show how ai.extract() converts unstructured technician and sensor notes into clean JSON fields using output_schema.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT t.reading_id, s.city, t.sensor_report
    FROM weather_telemetry t
    JOIN weather_stations s ON t.station_id = s.station_id
    ORDER BY t.recorded_at DESC
    LIMIT 5
)
SELECT
    reading_id,
    city,
    sensor_report,
    ai.extract(
        input => sensor_report,
        output_schema => '{"hazard_type": "string", "affected_infrastructure": "string", "recommended_action": "string"}'
    ) AS extracted_json
FROM recent;""",
            },
            {
                "title": "Example 2: Extract Visibility & Equipment Status Flags",
                "customer_pitch": "Parse boolean operational flags and visibility notes out of raw field logs to drive automated alert workflows.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT t.reading_id, s.city, t.sensor_report
    FROM weather_telemetry t
    JOIN weather_stations s ON t.station_id = s.station_id
    ORDER BY t.recorded_at DESC
    LIMIT 5
)
SELECT
    reading_id,
    city,
    ai.extract(
        input => sensor_report,
        output_schema => '{"requires_dispatch": "boolean", "visibility_impaired": "boolean", "primary_phenomenon": "string"}'
    ) AS operational_flags
FROM recent;""",
            },
        ],
        "ai_analyze_sentiment": [
            {
                "title": "Example 1: Score Urgency / Negative Tone of Field Reports",
                "customer_pitch": "Use ai.analyze_sentiment() to quickly separate calm nominal reports from alarming or negative weather incident narratives.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT t.reading_id, s.city, t.sensor_report
    FROM weather_telemetry t
    JOIN weather_stations s ON t.station_id = s.station_id
    ORDER BY t.recorded_at DESC
    LIMIT 6
)
SELECT
    reading_id,
    city,
    sensor_report,
    ai.analyze_sentiment(input => sensor_report) AS report_tone
FROM recent;""",
            },
            {
                "title": "Example 2: Distribution of Report Tone Across Recent Telemetry",
                "customer_pitch": "Aggregate sentiment across the latest sensor stream to build a quick pulse-check chart of network health.",
                "viz_hint": "bar",
                "sql": """WITH recent AS (
    SELECT sensor_report
    FROM weather_telemetry
    ORDER BY recorded_at DESC
    LIMIT 12
)
SELECT
    ai.analyze_sentiment(input => sensor_report) AS sentiment_label,
    COUNT(*) AS report_count
FROM recent
GROUP BY 1
ORDER BY report_count DESC;""",
            },
        ],
        "ai_embedding": [
            {
                "title": "Example 1: Generate 768d Embeddings via ai.embedding()",
                "customer_pitch": "Show AlloyDB generating 768-dimensional Vertex AI text-embedding-005 vectors directly inside SQL.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT t.reading_id, s.city, t.sensor_report
    FROM weather_telemetry t
    JOIN weather_stations s ON t.station_id = s.station_id
    ORDER BY t.recorded_at DESC
    LIMIT 5
)
SELECT
    reading_id,
    city,
    LEFT(sensor_report, 70) AS report_preview,
    ARRAY_LENGTH(ai.embedding('text-embedding-005', sensor_report), 1) AS vector_dimensions
FROM recent;""",
            },
            {
                "title": "Example 2: Semantic Search for Coastal Storm & Flooding Events",
                "customer_pitch": "Rank weather reports semantically similar to 'coastal flooding and high winds' using ai.embedding() + pgvector cosine distance (<=>).",
                "viz_hint": "table",
                "sql": """WITH q AS (
    SELECT ai.embedding('text-embedding-005', 'coastal storm surge, flash flooding, and severe gale winds')::vector AS q_vec
),
recent AS (
    SELECT t.reading_id, s.city, t.wind_kph, t.sensor_report
    FROM weather_telemetry t
    JOIN weather_stations s ON t.station_id = s.station_id
    ORDER BY t.recorded_at DESC
    LIMIT 10
)
SELECT
    r.reading_id,
    r.city,
    r.wind_kph,
    r.sensor_report,
    ROUND((1 - (ai.embedding('text-embedding-005', r.sensor_report)::vector <=> q.q_vec))::numeric, 4) AS cosine_similarity
FROM recent r
CROSS JOIN q
ORDER BY cosine_similarity DESC
LIMIT 6;""",
            },
        ],
        "ai_text_embedding": [
            {
                "title": "Example 1: Generate Gemini-Embedding-2 Vectors via ai.text_embedding()",
                "customer_pitch": "Showcase Google's next-gen gemini-embedding-2 model directly in SQL via ai.text_embedding(), producing 3072-dimensional semantic vectors.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT t.reading_id, s.city, t.sensor_report
    FROM weather_telemetry t
    JOIN weather_stations s ON t.station_id = s.station_id
    ORDER BY t.recorded_at DESC
    LIMIT 5
)
SELECT
    reading_id,
    city,
    LEFT(sensor_report, 70) AS report_preview,
    ARRAY_LENGTH(ai.text_embedding('gemini-embedding-2', sensor_report), 1) AS vector_dimensions
FROM recent;""",
            },
            {
                "title": "Example 2: Semantic Air-Quality & Wildfire Smoke Retrieval",
                "customer_pitch": "Use ai.text_embedding('gemini-embedding-2', ...) with pgvector to retrieve smoke and respiratory hazard reports by meaning.",
                "viz_hint": "table",
                "sql": """WITH q AS (
    SELECT ai.text_embedding('gemini-embedding-2', 'wildfire smoke plume hazardous PM2.5 air quality health warning')::vector AS q_vec
),
recent AS (
    SELECT t.reading_id, s.city, t.air_quality_index, t.sensor_report
    FROM weather_telemetry t
    JOIN weather_stations s ON t.station_id = s.station_id
    ORDER BY t.recorded_at DESC
    LIMIT 10
)
SELECT
    r.reading_id,
    r.city,
    r.air_quality_index,
    r.sensor_report,
    ROUND((1 - (ai.text_embedding('gemini-embedding-2', r.sensor_report)::vector <=> q.q_vec))::numeric, 4) AS cosine_similarity
FROM recent r
CROSS JOIN q
ORDER BY cosine_similarity DESC
LIMIT 6;""",
            },
        ],
    },

    # =========================================================================
    # 2. MONEY TRANSFER FRAUD DETECTION (sentinel_pay_ledger)
    # =========================================================================
    "fraud_detection": {
        "ai_if": [
            {
                "title": "Example 1: Catch Social Engineering & Structuring in Memos",
                "customer_pitch": "Traditional rules miss novel social engineering (CEO impersonation, smurfing hints, mule scams). Show how ai.if() catches suspicious intent directly in SQL.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT m.tx_id, a.holder_name, m.amount_usd, m.dest_country, m.channel, m.merchant_memo
    FROM money_transfers m
    JOIN accounts a ON m.sender_account_id = a.account_id
    ORDER BY m.created_at DESC
    LIMIT 12
)
SELECT tx_id, holder_name, amount_usd, dest_country, channel, merchant_memo
FROM recent
WHERE ai.if(
    prompt => 'Does this money transfer memo show signs of fraud, structuring to evade reporting, impersonation, or money mule activity? Memo: ' || merchant_memo
)
ORDER BY amount_usd DESC;""",
            },
            {
                "title": "Example 2: Flag High-Value Account Takeover Anomalies",
                "customer_pitch": "Combine structured account baselines with unstructured memos inside ai.if() to isolate high-confidence account takeover wires.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT m.tx_id, a.holder_name, a.typical_tx_usd, m.amount_usd, m.device_fingerprint, m.merchant_memo
    FROM money_transfers m
    JOIN accounts a ON m.sender_account_id = a.account_id
    WHERE m.amount_usd > a.typical_tx_usd * 2
    ORDER BY m.created_at DESC
    LIMIT 12
)
SELECT tx_id, holder_name, typical_tx_usd, amount_usd, device_fingerprint, merchant_memo
FROM recent
WHERE ai.if(
    prompt => 'Does this transfer suggest an unauthorized account takeover, TOR/new device drain, or coercive urgency? Memo: ' || merchant_memo
);""",
            },
        ],
        "ai_rank": [
            {
                "title": "Example 1: Prioritize Investigator Queue by AML Risk",
                "customer_pitch": "Show compliance teams how ai.rank() orders pending transfers by money-laundering severity so analysts review the riskiest wires first.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT tx_id, amount_usd, source_country || ' -> ' || dest_country AS corridor, dest_country, merchant_memo
    FROM money_transfers
    ORDER BY created_at DESC
    LIMIT 10
)
SELECT
    tx_id,
    amount_usd,
    corridor,
    merchant_memo,
    ai.rank(
        prompt => 'Rank by highest anti-money-laundering (AML) and account takeover risk: Amount $' ||
                  amount_usd || ' to ' || dest_country || ', Memo: ' || merchant_memo
    ) AS risk_rank_score
FROM recent
ORDER BY risk_rank_score DESC;""",
            },
            {
                "title": "Example 2: Rank Transfers by Executive Impersonation (BEC) Likelihood",
                "customer_pitch": "Rerank wire transfers specifically to surface Business Email Compromise (CEO/CFO urgent offshore wire fraud) before settlement.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT tx_id, receiver_name, amount_usd, merchant_memo
    FROM money_transfers
    ORDER BY created_at DESC
    LIMIT 10
)
SELECT
    tx_id,
    receiver_name,
    amount_usd,
    merchant_memo,
    ai.rank(
        prompt => 'Rank by likelihood of Business Email Compromise (BEC) or executive impersonation wire fraud: ' || merchant_memo
    ) AS bec_score
FROM recent
ORDER BY bec_score DESC;""",
            },
        ],
        "ai_generate": [
            {
                "title": "Example 1: Draft SAR (Suspicious Activity Report) Triage Notes",
                "customer_pitch": "Highlight massive operational savings: AlloyDB drafts a structured compliance investigator note directly from the transaction row and account profile.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT m.tx_id, a.holder_name, a.typical_tx_usd, m.amount_usd, m.dest_country, m.merchant_memo
    FROM money_transfers m
    JOIN accounts a ON m.sender_account_id = a.account_id
    ORDER BY m.created_at DESC
    LIMIT 5
)
SELECT
    tx_id,
    holder_name,
    amount_usd,
    dest_country,
    ai.generate(
        prompt => 'Write a concise 2-sentence fraud analyst triage note explaining why this transfer should be reviewed or cleared. Sender: ' ||
                  holder_name || ' (typical tx $' || typical_tx_usd || '), Amount: $' || amount_usd ||
                  ', Destination: ' || dest_country || ', Memo: ' || merchant_memo
    ) AS investigator_note
FROM recent;""",
            },
            {
                "title": "Example 2: Generate Customer Verification SMS Prompts",
                "customer_pitch": "Demonstrate generating polite, clear out-of-band customer verification messages for flagged transfers right inside SQL.",
                "viz_hint": "table",
                "sql": """WITH flagged AS (
    SELECT m.tx_id, a.holder_name, m.amount_usd, m.receiver_name, m.dest_country
    FROM money_transfers m
    JOIN accounts a ON m.sender_account_id = a.account_id
    WHERE m.status IN ('FLAGGED', 'PENDING_REVIEW', 'BLOCKED')
    ORDER BY m.created_at DESC
    LIMIT 5
)
SELECT
    tx_id,
    holder_name,
    amount_usd,
    ai.generate(
        prompt => 'Write a polite 1-sentence fraud-verification SMS to ' || holder_name ||
                  ' asking to confirm a $' || amount_usd || ' transfer to ' || receiver_name || ' (' || dest_country || ').'
    ) AS verification_sms
FROM flagged;""",
            },
        ],
        "ai_summarize": [
            {
                "title": "Example 1: Summarize Individual Suspicious Payment Narratives",
                "customer_pitch": "Distill verbose transfer memos and routing context into a crisp 1-line summary for rapid fraud queue scanning.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT tx_id, amount_usd, channel, source_country, dest_country, merchant_memo
    FROM money_transfers
    ORDER BY created_at DESC
    LIMIT 5
)
SELECT
    tx_id,
    amount_usd,
    merchant_memo,
    ai.summarize(
        input => 'Transfer of $' || amount_usd || ' via ' || channel || ' from ' || source_country ||
                 ' to ' || dest_country || '. Memo: ' || merchant_memo
    ) AS tx_summary
FROM recent;""",
            },
            {
                "title": "Example 2: Summarize High-Risk Blocked & Flagged Wires",
                "customer_pitch": "Focus ai.summarize() only on escalated transactions so compliance managers get instant readable case synopses.",
                "viz_hint": "table",
                "sql": """WITH flagged AS (
    SELECT tx_id, status, amount_usd, merchant_memo
    FROM money_transfers
    WHERE status IN ('FLAGGED', 'BLOCKED', 'PENDING_REVIEW')
    ORDER BY amount_usd DESC
    LIMIT 5
)
SELECT
    tx_id,
    status,
    amount_usd,
    ai.summarize(input => merchant_memo) AS case_synopsis
FROM flagged;""",
            },
        ],
        "ai_agg_summarize": [
            {
                "title": "Example 1: Corridor Risk Summary via ai.agg_summarize()",
                "customer_pitch": "Roll up multiple transfers by destination corridor using native ai.agg_summarize() to brief AML leadership in one SQL query.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT dest_country, amount_usd, '$' || amount_usd || ' (' || channel || '): ' || merchant_memo AS tx_note
    FROM money_transfers
    ORDER BY created_at DESC
    LIMIT 16
)
SELECT
    dest_country,
    COUNT(*) AS tx_count,
    ROUND(SUM(amount_usd), 2) AS volume_usd,
    ai.agg_summarize(tx_note) AS corridor_summary
FROM recent
GROUP BY dest_country
ORDER BY volume_usd DESC
LIMIT 4;""",
            },
            {
                "title": "Example 2: Payment Channel Risk Digest with Custom Instructions",
                "customer_pitch": "Compare fraud patterns across WIRE, INSTANT, ACH, and CRYPTO_BRIDGE channels in a single aggregated AI query.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT channel, amount_usd, status || ' $' || amount_usd || ': ' || merchant_memo AS tx_note
    FROM money_transfers
    ORDER BY created_at DESC
    LIMIT 16
)
SELECT
    channel,
    COUNT(*) AS tx_count,
    ROUND(SUM(amount_usd), 2) AS total_usd,
    ai.agg_summarize(tx_note, 'Summarize the top fraud risk indicators in 1 sentence.') AS channel_risk_digest
FROM recent
GROUP BY channel
ORDER BY total_usd DESC;""",
            },
        ],
        "ai_classify": [
            {
                "title": "Example 1: Classify Transfers by Fraud Typology & Exposure",
                "customer_pitch": "Use ai.classify() to categorize raw payment memos into standard financial crime typologies and sum dollar exposure in one query.",
                "viz_hint": "bar",
                "sql": """WITH recent AS (
    SELECT merchant_memo, amount_usd
    FROM money_transfers
    ORDER BY created_at DESC
    LIMIT 12
)
SELECT
    ai.classify(
        input => merchant_memo,
        categories => ARRAY['Legitimate Payment', 'Structuring / Smurfing', 'BEC / Impersonation', 'Account Takeover', 'Mule / Scam']
    ) AS fraud_typology,
    COUNT(*) AS tx_count,
    ROUND(SUM(amount_usd), 2) AS total_usd
FROM recent
GROUP BY 1
ORDER BY total_usd DESC;""",
            },
            {
                "title": "Example 2: Route Transfers to Automated Action Tiers",
                "customer_pitch": "Demonstrate classifying live transfers into Auto-Approve, Step-Up MFA, or Manual Compliance Review buckets.",
                "viz_hint": "bar",
                "sql": """WITH recent AS (
    SELECT amount_usd, channel, merchant_memo
    FROM money_transfers
    ORDER BY created_at DESC
    LIMIT 12
)
SELECT
    ai.classify(
        input => 'Amount $' || amount_usd || ', Channel ' || channel || ', Memo: ' || merchant_memo,
        categories => ARRAY['Auto-Approve', 'Step-Up MFA Required', 'Hold for Compliance Review']
    ) AS recommended_action,
    COUNT(*) AS tx_count
FROM recent
GROUP BY 1
ORDER BY tx_count DESC;""",
            },
        ],
        "ai_extract": [
            {
                "title": "Example 1: Extract Red-Flag Compliance Indicators into JSON",
                "customer_pitch": "Pull structured compliance indicators (urgency_pressure, suspected_scheme, key_red_flag) out of free-text wire memos using output_schema.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT tx_id, amount_usd, merchant_memo
    FROM money_transfers
    ORDER BY created_at DESC
    LIMIT 5
)
SELECT
    tx_id,
    amount_usd,
    merchant_memo,
    ai.extract(
        input => merchant_memo,
        output_schema => '{"urgency_pressure": "boolean", "suspected_scheme": "string", "key_red_flag": "string"}'
    ) AS extracted_signals
FROM recent;""",
            },
            {
                "title": "Example 2: Extract Payment Purpose & Counterparty Clues",
                "customer_pitch": "Structure unstructured wire references into clean JSON fields for downstream KYC/AML enrichment.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT tx_id, receiver_name, merchant_memo
    FROM money_transfers
    ORDER BY created_at DESC
    LIMIT 5
)
SELECT
    tx_id,
    receiver_name,
    ai.extract(
        input => 'Receiver: ' || receiver_name || ' | Memo: ' || merchant_memo,
        output_schema => '{"stated_purpose": "string", "mentions_crypto_or_giftcards": "boolean", "evasion_language_detected": "boolean"}'
    ) AS kyc_attributes
FROM recent;""",
            },
        ],
        "ai_analyze_sentiment": [
            {
                "title": "Example 1: Detect Coercive or Panicked Tone in Payment Memos",
                "customer_pitch": "Show how ai.analyze_sentiment() surfaces urgent, pressured, or abnormal phrasing in wire instructions.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT tx_id, amount_usd, merchant_memo
    FROM money_transfers
    ORDER BY created_at DESC
    LIMIT 6
)
SELECT
    tx_id,
    amount_usd,
    merchant_memo,
    ai.analyze_sentiment(input => merchant_memo) AS memo_sentiment
FROM recent;""",
            },
            {
                "title": "Example 2: Breakdown of Memo Sentiment Across Recent Transfers",
                "customer_pitch": "Group transfers by sentiment tone to monitor shifts in suspicious or high-pressure payment memos.",
                "viz_hint": "bar",
                "sql": """WITH recent AS (
    SELECT merchant_memo, amount_usd
    FROM money_transfers
    ORDER BY created_at DESC
    LIMIT 12
)
SELECT
    ai.analyze_sentiment(input => merchant_memo) AS sentiment_label,
    COUNT(*) AS tx_count,
    ROUND(AVG(amount_usd), 2) AS avg_amount_usd
FROM recent
GROUP BY 1
ORDER BY tx_count DESC;""",
            },
        ],
        "ai_embedding": [
            {
                "title": "Example 1: Generate 768d Embeddings for Payment Memos",
                "customer_pitch": "Show AlloyDB vectorizing transaction memos natively via ai.embedding('text-embedding-005', ...) for fraud ring matching.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT tx_id, amount_usd, merchant_memo
    FROM money_transfers
    ORDER BY created_at DESC
    LIMIT 5
)
SELECT
    tx_id,
    amount_usd,
    LEFT(merchant_memo, 65) AS memo_preview,
    ARRAY_LENGTH(ai.embedding('text-embedding-005', merchant_memo), 1) AS vector_dimensions
FROM recent;""",
            },
            {
                "title": "Example 2: Find Transfers Similar to Crypto Structuring Pattern",
                "customer_pitch": "Perform semantic similarity search to uncover copycat fraud memos that evade exact keyword filters.",
                "viz_hint": "table",
                "sql": """WITH q AS (
    SELECT ai.embedding('text-embedding-005', 'split wire transfer under 10k reporting limit to crypto OTC offshore escrow')::vector AS q_vec
),
recent AS (
    SELECT tx_id, amount_usd, dest_country, merchant_memo
    FROM money_transfers
    ORDER BY created_at DESC
    LIMIT 10
)
SELECT
    r.tx_id,
    r.amount_usd,
    r.dest_country,
    r.merchant_memo,
    ROUND((1 - (ai.embedding('text-embedding-005', r.merchant_memo)::vector <=> q.q_vec))::numeric, 4) AS cosine_similarity
FROM recent r
CROSS JOIN q
ORDER BY cosine_similarity DESC
LIMIT 6;""",
            },
        ],
        "ai_text_embedding": [
            {
                "title": "Example 1: Generate Gemini-Embedding-2 Vectors for Transfers",
                "customer_pitch": "Use ai.text_embedding('gemini-embedding-2', ...) to build high-resolution 3072d fraud-memo embeddings directly in AlloyDB.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT tx_id, amount_usd, merchant_memo
    FROM money_transfers
    ORDER BY created_at DESC
    LIMIT 5
)
SELECT
    tx_id,
    amount_usd,
    LEFT(merchant_memo, 65) AS memo_preview,
    ARRAY_LENGTH(ai.text_embedding('gemini-embedding-2', merchant_memo), 1) AS vector_dimensions
FROM recent;""",
            },
            {
                "title": "Example 2: Semantic Search for CEO Impersonation Scams",
                "customer_pitch": "Match incoming wires against a natural-language description of Business Email Compromise using gemini-embedding-2.",
                "viz_hint": "table",
                "sql": """WITH q AS (
    SELECT ai.text_embedding('gemini-embedding-2', 'CEO confidential emergency acquisition wire do not call finance offshore escrow')::vector AS q_vec
),
recent AS (
    SELECT tx_id, amount_usd, dest_country, merchant_memo
    FROM money_transfers
    ORDER BY created_at DESC
    LIMIT 10
)
SELECT
    r.tx_id,
    r.amount_usd,
    r.dest_country,
    r.merchant_memo,
    ROUND((1 - (ai.text_embedding('gemini-embedding-2', r.merchant_memo)::vector <=> q.q_vec))::numeric, 4) AS cosine_similarity
FROM recent r
CROSS JOIN q
ORDER BY cosine_similarity DESC
LIMIT 6;""",
            },
        ],
    },

    # =========================================================================
    # 3. LIVE MULTIPLAYER GAMING TELEMETRY (nexus_arena_live)
    # =========================================================================
    "gaming": {
        "ai_if": [
            {
                "title": "Example 1: Real-Time Toxicity & Anti-Cheat Detection",
                "customer_pitch": "Show gaming studios how ai.if() catches toxic chat, boosting spam, and suspicious aimbot telemetry in real time—no separate moderation service needed.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, p.gamertag, e.game_mode, e.kills, e.deaths, e.chat_message, e.telemetry_note
    FROM match_events e
    JOIN players p ON e.player_id = p.player_id
    ORDER BY e.recorded_at DESC
    LIMIT 12
)
SELECT event_id, gamertag, game_mode, kills, deaths, chat_message, telemetry_note
FROM recent
WHERE ai.if(
    prompt => 'Does this player chat or telemetry indicate toxic harassment, cheating/aimbot, or intentional griefing? Chat: ' ||
              chat_message || ' | Telemetry: ' || telemetry_note
);""",
            },
            {
                "title": "Example 2: Isolate Server Lag & Infrastructure Complaints",
                "customer_pitch": "Filter live player chat to find genuine network/relay degradation complaints for SRE escalation.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, p.gamertag, p.region, e.latency_ms, e.chat_message, e.telemetry_note
    FROM match_events e
    JOIN players p ON e.player_id = p.player_id
    ORDER BY e.recorded_at DESC
    LIMIT 12
)
SELECT event_id, gamertag, region, latency_ms, chat_message, telemetry_note
FROM recent
WHERE ai.if(
    prompt => 'Is the player or telemetry reporting server lag, high ping, packet loss, or rubber-banding? Chat: ' ||
              chat_message || ' | Note: ' || telemetry_note
)
ORDER BY latency_ms DESC;""",
            },
        ],
        "ai_rank": [
            {
                "title": "Example 1: Prioritize Trust & Safety Moderation Queue",
                "customer_pitch": "Explain how ai.rank() scores match incidents so Trust & Safety teams ban active cheaters and severe griefers before they ruin more lobbies.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, p.gamertag, p.rank_tier, e.chat_message, e.telemetry_note
    FROM match_events e
    JOIN players p ON e.player_id = p.player_id
    ORDER BY e.recorded_at DESC
    LIMIT 10
)
SELECT
    event_id,
    gamertag,
    rank_tier,
    chat_message,
    telemetry_note,
    ai.rank(
        prompt => 'Rank by highest urgency for Trust & Safety ban review (cheating > griefing > toxicity > normal): ' ||
                  chat_message || ' | ' || telemetry_note
    ) AS moderation_priority
FROM recent
ORDER BY moderation_priority DESC;""",
            },
            {
                "title": "Example 2: Surface Highest-Value Gameplay Balance Feedback",
                "customer_pitch": "Rerank player messages to surface constructive weapon/map balance feedback for game designers.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, p.gamertag, e.map_name, e.chat_message
    FROM match_events e
    JOIN players p ON e.player_id = p.player_id
    ORDER BY e.recorded_at DESC
    LIMIT 10
)
SELECT
    event_id,
    gamertag,
    map_name,
    chat_message,
    ai.rank(
        prompt => 'Rank by most constructive and actionable game design feedback about maps, weapons, or balance: ' || chat_message
    ) AS feedback_value
FROM recent
ORDER BY feedback_value DESC;""",
            },
        ],
        "ai_generate": [
            {
                "title": "Example 1: Generate Personalized Post-Match Coaching & Notices",
                "customer_pitch": "Demonstrate in-database generative AI creating tailored player feedback, lag apologies, or moderation warnings straight from match telemetry.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT p.gamertag, e.map_name, e.kills, e.deaths, e.latency_ms, e.chat_message, e.telemetry_note
    FROM match_events e
    JOIN players p ON e.player_id = p.player_id
    ORDER BY e.recorded_at DESC
    LIMIT 5
)
SELECT
    gamertag,
    map_name,
    kills || '/' || deaths AS k_d,
    latency_ms,
    ai.generate(
        prompt => 'Write a short 1-sentence message to player ' || gamertag ||
                  ' (either a coaching tip, lag apology, or moderation warning) based on: ' ||
                  chat_message || ' | Telemetry: ' || telemetry_note
    ) AS automated_response
FROM recent;""",
            },
            {
                "title": "Example 2: Draft Anti-Cheat Investigation Tickets",
                "customer_pitch": "Automatically draft structured anti-cheat escalation tickets for high-kill anomalous matches.",
                "viz_hint": "table",
                "sql": """WITH top_kills AS (
    SELECT e.event_id, p.gamertag, p.account_age_days, e.kills, e.deaths, e.telemetry_note
    FROM match_events e
    JOIN players p ON e.player_id = p.player_id
    ORDER BY e.kills DESC
    LIMIT 5
)
SELECT
    event_id,
    gamertag,
    account_age_days,
    kills,
    deaths,
    ai.generate(
        prompt => 'Write a 2-sentence anti-cheat review ticket for account ' || gamertag ||
                  ' (age ' || account_age_days || ' days, ' || kills || ' kills / ' || deaths ||
                  ' deaths) given telemetry: ' || telemetry_note
    ) AS anticheat_ticket
FROM top_kills;""",
            },
        ],
        "ai_summarize": [
            {
                "title": "Example 1: Summarize Individual Match Incident Reports",
                "customer_pitch": "Condense combined chat and anti-cheat telemetry into a clean 1-line moderator summary per match event.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, p.gamertag, e.map_name, e.chat_message, e.telemetry_note
    FROM match_events e
    JOIN players p ON e.player_id = p.player_id
    ORDER BY e.recorded_at DESC
    LIMIT 5
)
SELECT
    event_id,
    gamertag,
    map_name,
    ai.summarize(
        input => 'Chat: ' || chat_message || ' | Telemetry: ' || telemetry_note
    ) AS incident_summary
FROM recent;""",
            },
            {
                "title": "Example 2: Summarize High-Latency Player Sessions",
                "customer_pitch": "Give LiveOps engineers quick summaries of matches experiencing elevated ping or packet loss.",
                "viz_hint": "table",
                "sql": """WITH high_ping AS (
    SELECT e.event_id, p.region, e.latency_ms, e.chat_message, e.telemetry_note
    FROM match_events e
    JOIN players p ON e.player_id = p.player_id
    ORDER BY e.latency_ms DESC
    LIMIT 5
)
SELECT
    event_id,
    region,
    latency_ms,
    ai.summarize(
        input => 'Region ' || region || ', Ping ' || latency_ms || 'ms. Player said: ' ||
                 chat_message || ' Telemetry: ' || telemetry_note
    ) AS network_issue_summary
FROM high_ping;""",
            },
        ],
        "ai_agg_summarize": [
            {
                "title": "Example 1: LiveOps Match Health by Map via ai.agg_summarize()",
                "customer_pitch": "Give LiveOps managers an instant natural-language pulse check on every map using native ai.agg_summarize().",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT map_name, chat_message || ' (' || telemetry_note || ')' AS match_note
    FROM match_events
    ORDER BY recorded_at DESC
    LIMIT 16
)
SELECT
    map_name,
    COUNT(*) AS events_sampled,
    ai.agg_summarize(match_note) AS liveops_summary
FROM recent
GROUP BY map_name;""",
            },
            {
                "title": "Example 2: Regional Community Health Rollup",
                "customer_pitch": "Aggregate match events by player region with custom instructions to compare server stability and community toxicity.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT p.region, e.latency_ms, e.chat_message || ' | ' || e.telemetry_note AS note
    FROM (
        SELECT player_id, latency_ms, chat_message, telemetry_note
        FROM match_events
        ORDER BY recorded_at DESC
        LIMIT 16
    ) e
    JOIN players p ON e.player_id = p.player_id
)
SELECT
    region,
    COUNT(*) AS match_events,
    ROUND(AVG(latency_ms), 0) AS avg_ping_ms,
    ai.agg_summarize(note, 'Summarize community toxicity, cheating, and lag in 1 sentence.') AS regional_health_digest
FROM recent
GROUP BY region
LIMIT 4;""",
            },
        ],
        "ai_classify": [
            {
                "title": "Example 1: Classify Live Player Events & Moderation Types",
                "customer_pitch": "Turn raw lobby chat and telemetry notes into structured Trust & Safety and Ops categories with smart batching.",
                "viz_hint": "bar",
                "sql": """WITH recent AS (
    SELECT chat_message, telemetry_note, latency_ms
    FROM match_events
    ORDER BY recorded_at DESC
    LIMIT 12
)
SELECT
    ai.classify(
        input => chat_message || ' ' || telemetry_note,
        categories => ARRAY['Healthy Gameplay', 'Suspected Cheating', 'Toxicity / Griefing', 'Server Lag Issue', 'Game Balance Feedback']
    ) AS event_class,
    COUNT(*) AS event_count,
    ROUND(AVG(latency_ms), 0) AS avg_ping_ms
FROM recent
GROUP BY 1
ORDER BY event_count DESC;""",
            },
            {
                "title": "Example 2: Classify Enforcement Action Needed",
                "customer_pitch": "Categorize player incidents directly into enforcement tiers (No Action, Chat Mute, Hardware Ban Review).",
                "viz_hint": "bar",
                "sql": """WITH recent AS (
    SELECT chat_message, telemetry_note
    FROM match_events
    ORDER BY recorded_at DESC
    LIMIT 12
)
SELECT
    ai.classify(
        input => chat_message || ' | ' || telemetry_note,
        categories => ARRAY['No Action', 'Chat Warning / Mute', 'Temp Suspension', 'Anti-Cheat Ban Review']
    ) AS enforcement_tier,
    COUNT(*) AS player_events
FROM recent
GROUP BY 1
ORDER BY player_events DESC;""",
            },
        ],
        "ai_extract": [
            {
                "title": "Example 1: Extract Structured Anti-Cheat & Balance Signals",
                "customer_pitch": "Extract structured JSON (violation_type, sentiment, recommended_action) from unstructured chat and telemetry logs.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, p.gamertag, e.chat_message, e.telemetry_note
    FROM match_events e
    JOIN players p ON e.player_id = p.player_id
    ORDER BY e.recorded_at DESC
    LIMIT 5
)
SELECT
    event_id,
    gamertag,
    chat_message,
    ai.extract(
        input => 'Chat: ' || chat_message || ' | Telemetry: ' || telemetry_note,
        output_schema => '{"violation_type": "string", "sentiment": "string", "recommended_action": "string"}'
    ) AS structured_insight
FROM recent;""",
            },
            {
                "title": "Example 2: Extract Network & Gameplay Boolean Flags",
                "customer_pitch": "Pull structured boolean flags for cheating, toxicity, and lag out of match events for downstream analytics.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT event_id, map_name, chat_message, telemetry_note
    FROM match_events
    ORDER BY recorded_at DESC
    LIMIT 5
)
SELECT
    event_id,
    map_name,
    ai.extract(
        input => chat_message || ' | ' || telemetry_note,
        output_schema => '{"suspected_aimbot": "boolean", "toxic_chat": "boolean", "lag_reported": "boolean", "summary_tag": "string"}'
    ) AS match_flags
FROM recent;""",
            },
        ],
        "ai_analyze_sentiment": [
            {
                "title": "Example 1: Score Player Chat Sentiment in Real Time",
                "customer_pitch": "Detect toxic or frustrated player messages immediately inside SQL using ai.analyze_sentiment().",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, p.gamertag, e.chat_message
    FROM match_events e
    JOIN players p ON e.player_id = p.player_id
    ORDER BY e.recorded_at DESC
    LIMIT 6
)
SELECT
    event_id,
    gamertag,
    chat_message,
    ai.analyze_sentiment(input => chat_message) AS chat_sentiment
FROM recent;""",
            },
            {
                "title": "Example 2: Community Sentiment Breakdown Chart",
                "customer_pitch": "Track the ratio of positive, neutral, and negative lobby chat to measure community health after a patch release.",
                "viz_hint": "bar",
                "sql": """WITH recent AS (
    SELECT chat_message
    FROM match_events
    ORDER BY recorded_at DESC
    LIMIT 12
)
SELECT
    ai.analyze_sentiment(input => chat_message) AS sentiment,
    COUNT(*) AS message_count
FROM recent
GROUP BY 1
ORDER BY message_count DESC;""",
            },
        ],
        "ai_embedding": [
            {
                "title": "Example 1: Embed In-Game Chat via ai.embedding()",
                "customer_pitch": "Generate 768-dimensional text-embedding-005 vectors for player chat right inside AlloyDB.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, p.gamertag, e.chat_message
    FROM match_events e
    JOIN players p ON e.player_id = p.player_id
    ORDER BY e.recorded_at DESC
    LIMIT 5
)
SELECT
    event_id,
    gamertag,
    LEFT(chat_message, 60) AS chat_preview,
    ARRAY_LENGTH(ai.embedding('text-embedding-005', chat_message), 1) AS vector_dimensions
FROM recent;""",
            },
            {
                "title": "Example 2: Semantic Search for Cheating & Aimbot Signals",
                "customer_pitch": "Search match logs semantically for 'impossible headshot accuracy and wallhack cheating' using pgvector cosine distance.",
                "viz_hint": "table",
                "sql": """WITH q AS (
    SELECT ai.embedding('text-embedding-005', 'aimbot wallhack 100 percent headshots through smoke cheating')::vector AS q_vec
),
recent AS (
    SELECT e.event_id, p.gamertag, e.kills, e.chat_message, e.telemetry_note
    FROM match_events e
    JOIN players p ON e.player_id = p.player_id
    ORDER BY e.recorded_at DESC
    LIMIT 10
)
SELECT
    r.event_id,
    r.gamertag,
    r.kills,
    r.telemetry_note,
    ROUND((1 - (ai.embedding('text-embedding-005', r.chat_message || ' ' || r.telemetry_note)::vector <=> q.q_vec))::numeric, 4) AS cosine_similarity
FROM recent r
CROSS JOIN q
ORDER BY cosine_similarity DESC
LIMIT 6;""",
            },
        ],
        "ai_text_embedding": [
            {
                "title": "Example 1: Generate Gemini-Embedding-2 Vectors for Match Logs",
                "customer_pitch": "Showcase ai.text_embedding('gemini-embedding-2', ...) generating 3072-dimensional semantic vectors for gaming telemetry.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, p.gamertag, e.telemetry_note
    FROM match_events e
    JOIN players p ON e.player_id = p.player_id
    ORDER BY e.recorded_at DESC
    LIMIT 5
)
SELECT
    event_id,
    gamertag,
    LEFT(telemetry_note, 65) AS telemetry_preview,
    ARRAY_LENGTH(ai.text_embedding('gemini-embedding-2', telemetry_note), 1) AS vector_dimensions
FROM recent;""",
            },
            {
                "title": "Example 2: Semantic Search for Server Lag & Packet Loss",
                "customer_pitch": "Use gemini-embedding-2 vectors to retrieve player complaints and relay telemetry describing rubber-banding and jitter.",
                "viz_hint": "table",
                "sql": """WITH q AS (
    SELECT ai.text_embedding('gemini-embedding-2', 'high ping server lag rubber banding UDP packet loss jitter')::vector AS q_vec
),
recent AS (
    SELECT e.event_id, p.gamertag, e.latency_ms, e.chat_message, e.telemetry_note
    FROM match_events e
    JOIN players p ON e.player_id = p.player_id
    ORDER BY e.recorded_at DESC
    LIMIT 10
)
SELECT
    r.event_id,
    r.gamertag,
    r.latency_ms,
    r.chat_message,
    ROUND((1 - (ai.text_embedding('gemini-embedding-2', r.chat_message || ' ' || r.telemetry_note)::vector <=> q.q_vec))::numeric, 4) AS cosine_similarity
FROM recent r
CROSS JOIN q
ORDER BY cosine_similarity DESC
LIMIT 6;""",
            },
        ],
    },

    # =========================================================================
    # 4. ENTERPRISE SECURITY EVENTS / SOC (aegis_soc_events)
    # =========================================================================
    "security_events": {
        "ai_if": [
            {
                "title": "Example 1: Identify Active Cyber Threats in Raw SIEM Logs",
                "customer_pitch": "Show CISOs and SOC teams how ai.if() cuts through alert fatigue by semantically identifying ransomware prep, exfiltration, and impossible travel.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, a.hostname, a.criticality, e.severity, e.event_type, e.raw_log
    FROM security_events e
    JOIN org_assets a ON e.asset_id = a.asset_id
    ORDER BY e.event_time DESC
    LIMIT 12
)
SELECT event_id, hostname, criticality, severity, event_type, raw_log
FROM recent
WHERE ai.if(
    prompt => 'Does this security log indicate an active cyberattack, credential compromise, ransomware precursor, or data exfiltration? Log: ' || raw_log
);""",
            },
            {
                "title": "Example 2: Filter Crown-Jewel Data Exfiltration & Privilege Escalation",
                "customer_pitch": "Combine asset criticality with natural-language intent filtering to isolate immediate P1 security incidents.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, a.hostname, a.department, e.user_principal, e.raw_log
    FROM security_events e
    JOIN org_assets a ON e.asset_id = a.asset_id
    WHERE a.criticality IN ('CRITICAL', 'HIGH')
    ORDER BY e.event_time DESC
    LIMIT 12
)
SELECT event_id, hostname, department, user_principal, raw_log
FROM recent
WHERE ai.if(
    prompt => 'Does this log show unauthorized privilege escalation, audit log tampering, or bulk outbound data exfiltration? Log: ' || raw_log
);""",
            },
        ],
        "ai_rank": [
            {
                "title": "Example 1: Rank Security Alerts by Blast Radius & Urgency",
                "customer_pitch": "Demonstrate ai.rank() prioritizing alerts by combining asset criticality with log semantics—surfacing Finance ERP and ransomware threats first.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, a.hostname, a.department, a.criticality, e.event_type, e.raw_log
    FROM security_events e
    JOIN org_assets a ON e.asset_id = a.asset_id
    ORDER BY e.event_time DESC
    LIMIT 10
)
SELECT
    event_id,
    hostname,
    department,
    criticality,
    event_type,
    raw_log,
    ai.rank(
        prompt => 'Rank by highest immediate incident response priority considering asset criticality (' ||
                  criticality || ') and threat impact: ' || raw_log
    ) AS soc_priority
FROM recent
ORDER BY soc_priority DESC;""",
            },
            {
                "title": "Example 2: Rank Alerts by Ransomware & Lateral Movement Risk",
                "customer_pitch": "Rerank endpoint logs specifically to catch shadow-copy deletion, SMB scanning, and PowerShell beacon injection before encryption starts.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, a.hostname, e.source_ip, e.raw_log
    FROM security_events e
    JOIN org_assets a ON e.asset_id = a.asset_id
    ORDER BY e.event_time DESC
    LIMIT 10
)
SELECT
    event_id,
    hostname,
    source_ip,
    raw_log,
    ai.rank(
        prompt => 'Rank by highest likelihood of active ransomware deployment, shadow copy deletion, or lateral movement: ' || raw_log
    ) AS ransomware_risk
FROM recent
ORDER BY ransomware_risk DESC;""",
            },
        ],
        "ai_generate": [
            {
                "title": "Example 1: Generate Instant SOC Containment Playbooks",
                "customer_pitch": "Turn raw SIEM telemetry into actionable L1/L2 SOC containment steps directly inside AlloyDB without copying sensitive logs to third-party tools.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, a.hostname, a.department, e.event_type, e.raw_log
    FROM security_events e
    JOIN org_assets a ON e.asset_id = a.asset_id
    ORDER BY e.event_time DESC
    LIMIT 5
)
SELECT
    event_id,
    hostname,
    event_type,
    ai.generate(
        prompt => 'As a senior SOC analyst, provide a concise 2-step immediate containment action for host ' ||
                  hostname || ' (' || department || ') given log: ' || raw_log
    ) AS containment_playbook
FROM recent;""",
            },
            {
                "title": "Example 2: Draft Executive CISO Incident Notifications",
                "customer_pitch": "Translate cryptic EDR and IAM logs into plain-English executive notifications for critical security incidents.",
                "viz_hint": "table",
                "sql": """WITH critical AS (
    SELECT e.event_id, a.hostname, a.department, e.severity, e.raw_log
    FROM security_events e
    JOIN org_assets a ON e.asset_id = a.asset_id
    WHERE e.severity IN ('HIGH', 'CRITICAL')
    ORDER BY e.event_time DESC
    LIMIT 5
)
SELECT
    event_id,
    department,
    severity,
    ai.generate(
        prompt => 'Write a calm, non-technical 1-sentence executive briefing for the CISO summarizing this security alert on ' ||
                  hostname || ' (' || department || '): ' || raw_log
    ) AS ciso_brief
FROM critical;""",
            },
        ],
        "ai_summarize": [
            {
                "title": "Example 1: Condense Raw SIEM & EDR Logs into 1-Liners",
                "customer_pitch": "Make dense command-line and syslog entries immediately readable for Tier-1 SOC analysts.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, a.hostname, e.severity, e.raw_log, e.analyst_context
    FROM security_events e
    JOIN org_assets a ON e.asset_id = a.asset_id
    ORDER BY e.event_time DESC
    LIMIT 5
)
SELECT
    event_id,
    hostname,
    severity,
    ai.summarize(input => raw_log || ' Context: ' || analyst_context) AS alert_summary
FROM recent;""",
            },
            {
                "title": "Example 2: Summarize Critical Asset Incident Context",
                "customer_pitch": "Focus summarization on CRITICAL assets to accelerate incident triage.",
                "viz_hint": "table",
                "sql": """WITH critical AS (
    SELECT e.event_id, a.hostname, a.owner_email, e.user_principal, e.raw_log
    FROM security_events e
    JOIN org_assets a ON e.asset_id = a.asset_id
    WHERE a.criticality = 'CRITICAL'
    ORDER BY e.event_time DESC
    LIMIT 5
)
SELECT
    event_id,
    hostname,
    user_principal,
    ai.summarize(
        input => 'Asset ' || hostname || ' (' || owner_email || '): ' || raw_log
    ) AS critical_summary
FROM critical;""",
            },
        ],
        "ai_agg_summarize": [
            {
                "title": "Example 1: Executive SOC Shift Handover via ai.agg_summarize()",
                "customer_pitch": "Aggregate events per business department and let native ai.agg_summarize() produce a crisp shift-handover briefing in seconds.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT a.department, e.severity || ' ' || e.event_type || ': ' || e.raw_log AS alert_note
    FROM (
        SELECT asset_id, severity, event_type, raw_log
        FROM security_events
        ORDER BY event_time DESC
        LIMIT 16
    ) e
    JOIN org_assets a ON e.asset_id = a.asset_id
)
SELECT
    department,
    COUNT(*) AS events_reviewed,
    ai.agg_summarize(alert_note) AS shift_summary
FROM recent
GROUP BY department
LIMIT 4;""",
            },
            {
                "title": "Example 2: Threat Summary Grouped by Event Type",
                "customer_pitch": "Roll up all recent alerts by telemetry source (EDR, IAM, Identity, Exfil) with custom SOC instructions.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT event_type, severity || ' on ' || user_principal || ': ' || raw_log AS alert_note
    FROM security_events
    ORDER BY event_time DESC
    LIMIT 16
)
SELECT
    event_type,
    COUNT(*) AS alert_count,
    ai.agg_summarize(alert_note, 'Summarize the primary threat pattern and urgency in 1 sentence.') AS tactic_digest
FROM recent
GROUP BY event_type
ORDER BY alert_count DESC
LIMIT 4;""",
            },
        ],
        "ai_classify": [
            {
                "title": "Example 1: Map Raw Logs to MITRE ATT&CK Tactics",
                "customer_pitch": "Use ai.classify() to map unstructured endpoint and identity logs into MITRE ATT&CK tactic categories for instant SOC dashboarding.",
                "viz_hint": "bar",
                "sql": """WITH recent AS (
    SELECT raw_log
    FROM security_events
    ORDER BY event_time DESC
    LIMIT 12
)
SELECT
    ai.classify(
        input => raw_log,
        categories => ARRAY['Benign Activity', 'Initial Access / Phishing', 'Privilege Escalation', 'Impact / Ransomware', 'Exfiltration']
    ) AS mitre_tactic,
    COUNT(*) AS alert_count
FROM recent
GROUP BY 1
ORDER BY alert_count DESC;""",
            },
            {
                "title": "Example 2: Classify Incident Response SLA Priority",
                "customer_pitch": "Automatically route raw SIEM alerts into P1 Immediate Isolation, P2 Investigate in 1h, or P4 Auto-Close buckets.",
                "viz_hint": "bar",
                "sql": """WITH recent AS (
    SELECT severity, event_type, raw_log
    FROM security_events
    ORDER BY event_time DESC
    LIMIT 12
)
SELECT
    ai.classify(
        input => severity || ' ' || event_type || ': ' || raw_log,
        categories => ARRAY['P1 - Immediate Host Isolation', 'P2 - Analyst Investigation', 'P4 - Benign / Auto-Close']
    ) AS response_sla,
    COUNT(*) AS alert_count
FROM recent
GROUP BY 1
ORDER BY alert_count DESC;""",
            },
        ],
        "ai_extract": [
            {
                "title": "Example 1: Extract IOCs & Entities into Structured JSON",
                "customer_pitch": "Show ai.extract() parsing raw syslog/EDR strings into structured JSON (attack_vector, ioc, requires_host_isolation) for automated SOAR triggers.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, a.hostname, e.raw_log
    FROM security_events e
    JOIN org_assets a ON e.asset_id = a.asset_id
    ORDER BY e.event_time DESC
    LIMIT 5
)
SELECT
    event_id,
    hostname,
    raw_log,
    ai.extract(
        input => raw_log,
        output_schema => '{"attack_vector": "string", "ioc": "string", "requires_host_isolation": "boolean"}'
    ) AS extracted_iocs
FROM recent;""",
            },
            {
                "title": "Example 2: Extract Targeted Accounts, Domains & Commands",
                "customer_pitch": "Parse suspicious binaries, external domains, and compromised accounts from raw logs without writing regex grok patterns.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT event_id, event_type, raw_log
    FROM security_events
    ORDER BY event_time DESC
    LIMIT 5
)
SELECT
    event_id,
    event_type,
    ai.extract(
        input => raw_log,
        output_schema => '{"suspicious_process_or_tool": "string", "external_destination": "string", "credential_theft_suspected": "boolean"}'
    ) AS parsed_artifacts
FROM recent;""",
            },
        ],
        "ai_analyze_sentiment": [
            {
                "title": "Example 1: Score Analyst Context & Log Alarm Tone",
                "customer_pitch": "Use ai.analyze_sentiment() to quickly distinguish routine benign audit notes from alarming threat descriptions.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, a.hostname, e.analyst_context
    FROM security_events e
    JOIN org_assets a ON e.asset_id = a.asset_id
    ORDER BY e.event_time DESC
    LIMIT 6
)
SELECT
    event_id,
    hostname,
    analyst_context,
    ai.analyze_sentiment(input => analyst_context) AS context_tone
FROM recent;""",
            },
            {
                "title": "Example 2: Tone Distribution Across SOC Notes",
                "customer_pitch": "Visualize the proportion of benign vs alarming analyst context notes across the latest SIEM stream.",
                "viz_hint": "bar",
                "sql": """WITH recent AS (
    SELECT analyst_context
    FROM security_events
    ORDER BY event_time DESC
    LIMIT 12
)
SELECT
    ai.analyze_sentiment(input => analyst_context) AS tone,
    COUNT(*) AS event_count
FROM recent
GROUP BY 1
ORDER BY event_count DESC;""",
            },
        ],
        "ai_embedding": [
            {
                "title": "Example 1: Generate 768d Vectors for Raw SIEM Logs",
                "customer_pitch": "Embed raw security logs directly inside AlloyDB via ai.embedding('text-embedding-005', ...) for behavioral threat hunting.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, a.hostname, e.raw_log
    FROM security_events e
    JOIN org_assets a ON e.asset_id = a.asset_id
    ORDER BY e.event_time DESC
    LIMIT 5
)
SELECT
    event_id,
    hostname,
    LEFT(raw_log, 65) AS log_preview,
    ARRAY_LENGTH(ai.embedding('text-embedding-005', raw_log), 1) AS vector_dimensions
FROM recent;""",
            },
            {
                "title": "Example 2: Threat Hunt for PowerShell & Ransomware Patterns",
                "customer_pitch": "Hunt across unstructured SIEM logs semantically for 'obfuscated PowerShell malware and ransomware shadow copy deletion'.",
                "viz_hint": "table",
                "sql": """WITH q AS (
    SELECT ai.embedding('text-embedding-005', 'encoded PowerShell malware download or vssadmin delete shadows ransomware')::vector AS q_vec
),
recent AS (
    SELECT e.event_id, a.hostname, e.severity, e.raw_log
    FROM security_events e
    JOIN org_assets a ON e.asset_id = a.asset_id
    ORDER BY e.event_time DESC
    LIMIT 10
)
SELECT
    r.event_id,
    r.hostname,
    r.severity,
    r.raw_log,
    ROUND((1 - (ai.embedding('text-embedding-005', r.raw_log)::vector <=> q.q_vec))::numeric, 4) AS cosine_similarity
FROM recent r
CROSS JOIN q
ORDER BY cosine_similarity DESC
LIMIT 6;""",
            },
        ],
        "ai_text_embedding": [
            {
                "title": "Example 1: Generate Gemini-Embedding-2 Vectors for SIEM Logs",
                "customer_pitch": "Showcase ai.text_embedding('gemini-embedding-2', ...) producing 3072-dimensional security telemetry vectors inside SQL.",
                "viz_hint": "table",
                "sql": """WITH recent AS (
    SELECT e.event_id, a.hostname, e.raw_log
    FROM security_events e
    JOIN org_assets a ON e.asset_id = a.asset_id
    ORDER BY e.event_time DESC
    LIMIT 5
)
SELECT
    event_id,
    hostname,
    LEFT(raw_log, 65) AS log_preview,
    ARRAY_LENGTH(ai.text_embedding('gemini-embedding-2', raw_log), 1) AS vector_dimensions
FROM recent;""",
            },
            {
                "title": "Example 2: Semantic Hunt for Credential Hijacking & Exfiltration",
                "customer_pitch": "Retrieve impossible travel and bulk payroll exfiltration events semantically using gemini-embedding-2 + pgvector.",
                "viz_hint": "table",
                "sql": """WITH q AS (
    SELECT ai.text_embedding('gemini-embedding-2', 'impossible travel credential hijack or off-hours bulk payroll archive exfiltration')::vector AS q_vec
),
recent AS (
    SELECT e.event_id, a.hostname, e.severity, e.raw_log
    FROM security_events e
    JOIN org_assets a ON e.asset_id = a.asset_id
    ORDER BY e.event_time DESC
    LIMIT 10
)
SELECT
    r.event_id,
    r.hostname,
    r.severity,
    r.raw_log,
    ROUND((1 - (ai.text_embedding('gemini-embedding-2', r.raw_log)::vector <=> q.q_vec))::numeric, 4) AS cosine_similarity
FROM recent r
CROSS JOIN q
ORDER BY cosine_similarity DESC
LIMIT 6;""",
            },
        ],
    },
}
