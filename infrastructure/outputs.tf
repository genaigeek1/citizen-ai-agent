output "bigquery_dataset" {
  value = google_bigquery_dataset.citizen_ai.dataset_id
}

output "service_account_email" {
  value = google_service_account.citizen_agent.email
}
