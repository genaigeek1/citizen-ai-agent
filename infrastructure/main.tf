###############################################################################
# Citizen AI Agent — Infrastructure
# Vertex AI, BigQuery (audit logs), IAM
###############################################################################

terraform {
  required_version = ">= 1.5"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# BigQuery — Audit Logs
resource "google_bigquery_dataset" "citizen_ai" {
  dataset_id    = "citizen_ai"
  friendly_name = "Citizen AI Agent"
  description   = "Audit logs, fairness metrics, and interaction analytics"
  location      = var.bq_location

  labels = {
    environment = var.environment
    team        = "citizen-ai"
  }
}

resource "google_bigquery_table" "audit_log" {
  dataset_id          = google_bigquery_dataset.citizen_ai.dataset_id
  table_id            = "audit_log"
  deletion_protection = true

  time_partitioning {
    type  = "DAY"
    field = "timestamp"
  }

  schema = file("${path.module}/schemas/audit_log.json")
}

# Service Account
resource "google_service_account" "citizen_agent" {
  account_id   = "citizen-ai-agent"
  display_name = "Citizen AI Agent"
  description  = "Service account for citizen AI agent operations"
}

resource "google_project_iam_member" "agent_bq" {
  project = var.project_id
  role    = "roles/bigquery.dataEditor"
  member  = "serviceAccount:${google_service_account.citizen_agent.email}"
}

resource "google_project_iam_member" "agent_vertex" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.citizen_agent.email}"
}

resource "google_project_iam_member" "agent_translate" {
  project = var.project_id
  role    = "roles/cloudtranslate.user"
  member  = "serviceAccount:${google_service_account.citizen_agent.email}"
}
