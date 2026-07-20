from django.db import models
from apps.sites.models import Site

class EnergyReading(models.Model):
    """
    Time-series energy meter reading record for a site.
    Stores imported power, exported power, and solar generation.
    """
    site = models.ForeignKey(
        Site,
        on_delete=models.CASCADE,
        related_name='readings',
        help_text="The associated Site for this energy reading"
    )
    timestamp = models.DateTimeField(db_index=True, help_text="Timestamp of the meter reading")
    imported_kwh = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        default=0.0,
        help_text="Grid electricity imported in kWh"
    )
    exported_kwh = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        default=0.0,
        help_text="Electricity exported back to grid in kWh"
    )
    solar_generation_kwh = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        default=0.0,
        help_text="Solar power generated in kWh"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        unique_together = ('site', 'timestamp')
        indexes = [
            models.Index(fields=['site', 'timestamp']),
        ]

    def __str__(self):
        return f"{self.site.site_code} @ {self.timestamp} - Imp: {self.imported_kwh}kWh, Solar: {self.solar_generation_kwh}kWh"
