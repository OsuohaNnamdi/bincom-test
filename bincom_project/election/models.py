# election/models.py
from django.db import models

class States(models.Model):
    state_id = models.IntegerField(primary_key=True)
    state_name = models.CharField(max_length=50)

    class Meta:
        db_table = 'states'

    def __str__(self):
        return self.state_name

class Lga(models.Model):
    uniqueid = models.AutoField(primary_key=True)
    lga_id = models.IntegerField()
    lga_name = models.CharField(max_length=50)
    state_id = models.IntegerField()  # References states.state_id
    lga_description = models.TextField(blank=True)
    entered_by_user = models.CharField(max_length=50, blank=True)
    date_entered = models.DateTimeField(auto_now_add=True)
    user_ip_address = models.CharField(max_length=50, blank=True)

    class Meta:
        db_table = 'lga'

    def __str__(self):
        return self.lga_name

class Ward(models.Model):
    uniqueid = models.AutoField(primary_key=True)
    ward_id = models.IntegerField()
    ward_name = models.CharField(max_length=50)
    lga_id = models.IntegerField()  # References lga.lga_id
    ward_description = models.TextField(blank=True)
    entered_by_user = models.CharField(max_length=50, blank=True)
    date_entered = models.DateTimeField(auto_now_add=True)
    user_ip_address = models.CharField(max_length=50, blank=True)

    class Meta:
        db_table = 'ward'

    def __str__(self):
        return self.ward_name

class PollingUnit(models.Model):
    uniqueid = models.AutoField(primary_key=True)
    polling_unit_id = models.IntegerField()
    ward_id = models.IntegerField()  # References ward.ward_id
    lga_id = models.IntegerField()   # References lga.lga_id
    uniquewardid = models.IntegerField(null=True, blank=True)
    polling_unit_number = models.CharField(max_length=50, blank=True)
    polling_unit_name = models.CharField(max_length=100, blank=True)
    polling_unit_description = models.TextField(blank=True)
    lat = models.CharField(max_length=255, blank=True)
    long = models.CharField(max_length=255, blank=True)
    entered_by_user = models.CharField(max_length=50, blank=True)
    date_entered = models.DateTimeField(null=True, blank=True)
    user_ip_address = models.CharField(max_length=50, blank=True)

    class Meta:
        db_table = 'polling_unit'

    def __str__(self):
        return f"{self.polling_unit_name} ({self.polling_unit_id})"

class AnnouncedPuResults(models.Model):
    result_id = models.AutoField(primary_key=True)
    polling_unit_uniqueid = models.CharField(max_length=50)  # Note: This is string in some versions
    party_abbreviation = models.CharField(max_length=4)
    party_score = models.IntegerField()
    entered_by_user = models.CharField(max_length=50, blank=True)
    date_entered = models.DateTimeField(auto_now_add=True)
    user_ip_address = models.CharField(max_length=50, blank=True)

    class Meta:
        db_table = 'announced_pu_results'

    def __str__(self):
        return f"{self.party_abbreviation}: {self.party_score}"

class AnnouncedLgaResults(models.Model):
    result_id = models.AutoField(primary_key=True)
    lga_name = models.CharField(max_length=50)
    party_abbreviation = models.CharField(max_length=4)
    party_score = models.IntegerField()
    entered_by_user = models.CharField(max_length=50, blank=True)
    date_entered = models.DateTimeField(auto_now_add=True)
    user_ip_address = models.CharField(max_length=50, blank=True)

    class Meta:
        db_table = 'announced_lga_results'

    def __str__(self):
        return f"{self.lga_name} - {self.party_abbreviation}: {self.party_score}"

class Party(models.Model):
    partyid = models.CharField(max_length=11, primary_key=True)
    partyname = models.CharField(max_length=11)

    class Meta:
        db_table = 'party'

    def __str__(self):
        return self.partyname