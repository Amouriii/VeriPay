FROM python:3.12-slim AS models
WORKDIR /app
ENV PYTHONPATH=/app/ml:/app OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONUNBUFFERED=1
# Track the base distribution’s current OpenMP runtime for XGBoost.
# hadolint ignore=DL3008
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY infra/compose/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY datasets/synthetic/transactions_labeled.csv datasets/synthetic/
COPY ml/ ml/
RUN python -m supervised.train --version xgb-demo-1 && python -m anomaly.train --version iforest-demo-1
FROM models
WORKDIR /app/services/runtime
ENV HTTP_PORT=8000
COPY libs/veripay_common/veripay_common veripay_common/
COPY services/supervised_model/veripay_supervised_model veripay_supervised_model/
COPY services/anomaly_model/veripay_anomaly_model veripay_anomaly_model/
COPY services/risk_fusion/veripay_risk_fusion veripay_risk_fusion/
COPY services/decision_engine/veripay_decision_engine veripay_decision_engine/
COPY services/investigation_agent/veripay_investigation_agent veripay_investigation_agent/
COPY services/feedback_loop/veripay_feedback_loop veripay_feedback_loop/
COPY services/graph_engine/veripay_graph_engine veripay_graph_engine/
COPY services/model_monitor/veripay_model_monitor veripay_model_monitor/
COPY services/analyst_api/veripay_analyst_api veripay_analyst_api/
COPY streaming/payments.py streaming/visa_sandbox.py scripts/smoke_test.py ./
