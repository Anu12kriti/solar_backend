from django.db import models

class Site(models.Model):
    """
    Represents an energy installation site/facility.
    """
    name = models.CharField(max_length=255, help_text="Name of the site/facility")
    utility = models.CharField(max_length=255, help_text="Utility provider name")
    address = models.TextField(help_text="Physical address of the site")
    site_code = models.CharField(
        max_length=50, 
        unique=True, 
        db_index=True, 
        help_text="Unique identifier code for the site"
    )
    location = models.CharField(max_length=255, blank=True, null=True, help_text="Geographic location or region")
    capacity_kw = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        blank=True, 
        null=True, 
        help_text="Installed solar/system capacity in kW"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.site_code})"
