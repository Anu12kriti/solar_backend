import os
import logging
import pandas as pd
from celery import shared_task
from django.utils import timezone
from django.db import transaction
from apps.jobs.models import UploadJob
from apps.sites.models import Site
from .models import EnergyReading

logger = logging.getLogger('celery')

@shared_task(bind=True)
def process_csv_upload_task(self, job_id, file_path):
    """
    Celery background task to process uploaded CSV file:
    - Parses CSV using Pandas
    - Validates site IDs and timestamp data
    - Performs efficient bulk creation of EnergyReading records
    - Updates UploadJob progress and status
    """
    logger.info(f"Starting CSV processing for Job ID: {job_id}")

    try:
        job = UploadJob.objects.get(id=job_id)
    except UploadJob.DoesNotExist:
        logger.error(f"UploadJob {job_id} not found in database.")
        return

    job.status = UploadJob.STATUS_PROCESSING
    job.save(update_fields=['status'])

    try:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Uploaded file not found at {file_path}")

        df = pd.read_csv(file_path)

        # Expected required columns in CSV
        required_cols = {'site_id', 'timestamp', 'imported_kwh', 'exported_kwh', 'solar_generation_kwh'}
        if not required_cols.issubset(set(df.columns)):
            missing = required_cols - set(df.columns)
            raise ValueError(f"Missing required CSV columns: {', '.join(missing)}")

        job.total_rows = len(df)
        job.save(update_fields=['total_rows'])

        # Pre-fetch existing sites into a lookup dict to minimize DB queries
        site_map = {site.id: site for site in Site.objects.all()}

        readings_to_create = []
        batch_size = 500
        processed_count = 0

        for idx, row in df.iterrows():
            site_id = int(row['site_id'])
            if site_id not in site_map:
                logger.warning(f"Row {idx+1}: Site ID {site_id} does not exist. Skipping row.")
                continue

            site_obj = site_map[site_id]
            ts = pd.to_datetime(row['timestamp'])

            reading = EnergyReading(
                site=site_obj,
                timestamp=ts,
                imported_kwh=float(row.get('imported_kwh', 0.0)),
                exported_kwh=float(row.get('exported_kwh', 0.0)),
                solar_generation_kwh=float(row.get('solar_generation_kwh', 0.0))
            )
            readings_to_create.append(reading)
            processed_count += 1

            if len(readings_to_create) >= batch_size:
                with transaction.atomic():
                    EnergyReading.objects.bulk_create(
                        readings_to_create, 
                        ignore_conflicts=True
                    )
                job.processed_rows = processed_count
                job.save(update_fields=['processed_rows'])
                readings_to_create = []

        # Save remaining records in final batch
        if readings_to_create:
            with transaction.atomic():
                EnergyReading.objects.bulk_create(
                    readings_to_create, 
                    ignore_conflicts=True
                )

        job.processed_rows = processed_count
        job.status = UploadJob.STATUS_SUCCESS
        job.completed_at = timezone.now()
        job.save(update_fields=['processed_rows', 'status', 'completed_at'])

        logger.info(f"Successfully processed Job {job_id}. Total records created/updated: {processed_count}")

    except Exception as e:
        logger.error(f"Error processing CSV for Job {job_id}: {str(e)}", exc_info=True)
        job.status = UploadJob.STATUS_FAILED
        job.error_message = str(e)
        job.save(update_fields=['status', 'error_message'])

    finally:
        # Clean up temporary CSV file from filesystem
        if os.path.exists(file_path):
            os.remove(file_path)
