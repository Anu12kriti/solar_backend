import numpy as np
import pandas as pd
import logging

logger = logging.getLogger('apps')

def calculate_stats_numpy(data_array):
    """
    Computes statistical metrics using NumPy vector operations:
    - Min
    - Max
    - Mean
    - Standard Deviation
    - Load Factor (Mean / Max)
    """
    arr = np.array(data_array, dtype=np.float64)
    if arr.size == 0:
        return {
            "min": 0.0,
            "max": 0.0,
            "mean": 0.0,
            "std_dev": 0.0,
            "load_factor": 0.0
        }

    min_val = float(np.min(arr))
    max_val = float(np.max(arr))
    mean_val = float(np.mean(arr))
    std_val = float(np.std(arr))
    
    # Load Factor = Average Load / Peak Load
    load_factor = float(mean_val / max_val) if max_val > 0 else 0.0

    return {
        "min": round(min_val, 4),
        "max": round(max_val, 4),
        "mean": round(mean_val, 4),
        "std_dev": round(std_val, 4),
        "load_factor": round(load_factor, 4)
    }


def compute_daily_analytics(readings_qs, site_id):
    """
    Processes energy readings queryset into Pandas DataFrame,
    aggregates daily totals, and applies NumPy statistical calculations.
    """
    values = list(readings_qs.values('timestamp', 'imported_kwh', 'exported_kwh', 'solar_generation_kwh'))
    if not values:
        return {
            "site_id": site_id,
            "period": "daily",
            "total_records": 0,
            "daily_breakdown": [],
            "summary_statistics": {
                "imported_kwh": calculate_stats_numpy([]),
                "exported_kwh": calculate_stats_numpy([]),
                "solar_generation_kwh": calculate_stats_numpy([]),
            }
        }

    # Convert queryset to Pandas DataFrame
    df = pd.DataFrame(values)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Cast decimals to float64 for NumPy vector operations
    for col in ['imported_kwh', 'exported_kwh', 'solar_generation_kwh']:
        df[col] = df[col].astype(float)

    # Group by Date
    df['date'] = df['timestamp'].dt.date.astype(str)
    daily_grouped = df.groupby('date')[['imported_kwh', 'exported_kwh', 'solar_generation_kwh']].agg(['sum', 'mean', 'max']).reset_index()

    breakdown = []
    for date_str, group in df.groupby('date'):
        breakdown.append({
            "date": date_str,
            "total_imported_kwh": round(float(group['imported_kwh'].sum()), 4),
            "total_exported_kwh": round(float(group['exported_kwh'].sum()), 4),
            "total_solar_generation_kwh": round(float(group['solar_generation_kwh'].sum()), 4),
            "peak_imported_kwh": round(float(group['imported_kwh'].max()), 4),
        })

    # Summary Statistics across all interval readings in the date range
    summary_stats = {
        "imported_kwh": calculate_stats_numpy(df['imported_kwh'].to_numpy()),
        "exported_kwh": calculate_stats_numpy(df['exported_kwh'].to_numpy()),
        "solar_generation_kwh": calculate_stats_numpy(df['solar_generation_kwh'].to_numpy()),
    }

    return {
        "site_id": site_id,
        "period": "daily",
        "total_records": len(df),
        "daily_breakdown": breakdown,
        "summary_statistics": summary_stats
    }


def compute_monthly_analytics(readings_qs, site_id):
    """
    Processes energy readings queryset into Pandas DataFrame,
    aggregates monthly totals, and applies NumPy statistical calculations.
    """
    values = list(readings_qs.values('timestamp', 'imported_kwh', 'exported_kwh', 'solar_generation_kwh'))
    if not values:
        return {
            "site_id": site_id,
            "period": "monthly",
            "total_records": 0,
            "monthly_breakdown": [],
            "summary_statistics": {
                "imported_kwh": calculate_stats_numpy([]),
                "exported_kwh": calculate_stats_numpy([]),
                "solar_generation_kwh": calculate_stats_numpy([]),
            }
        }

    df = pd.DataFrame(values)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    for col in ['imported_kwh', 'exported_kwh', 'solar_generation_kwh']:
        df[col] = df[col].astype(float)

    df['month'] = df['timestamp'].dt.to_period('M').astype(str)

    breakdown = []
    for month_str, group in df.groupby('month'):
        breakdown.append({
            "month": month_str,
            "total_imported_kwh": round(float(group['imported_kwh'].sum()), 4),
            "total_exported_kwh": round(float(group['exported_kwh'].sum()), 4),
            "total_solar_generation_kwh": round(float(group['solar_generation_kwh'].sum()), 4),
            "peak_imported_kwh": round(float(group['imported_kwh'].max()), 4),
            "avg_imported_kwh": round(float(group['imported_kwh'].mean()), 4),
        })

    summary_stats = {
        "imported_kwh": calculate_stats_numpy(df['imported_kwh'].to_numpy()),
        "exported_kwh": calculate_stats_numpy(df['exported_kwh'].to_numpy()),
        "solar_generation_kwh": calculate_stats_numpy(df['solar_generation_kwh'].to_numpy()),
    }

    return {
        "site_id": site_id,
        "period": "monthly",
        "total_records": len(df),
        "monthly_breakdown": breakdown,
        "summary_statistics": summary_stats
    }
