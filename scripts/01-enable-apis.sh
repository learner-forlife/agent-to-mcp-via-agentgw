#!/usr/bin/env bash
set -euo pipefail
gcloud config set project "$PROJECT_ID"
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com \
  compute.googleapis.com networksecurity.googleapis.com networkservices.googleapis.com \
  iam.googleapis.com iap.googleapis.com agentregistry.googleapis.com aiplatform.googleapis.com \
  storage.googleapis.com telemetry.googleapis.com cloudtrace.googleapis.com \
  logging.googleapis.com monitoring.googleapis.com
