# election/admin.py
from django.contrib import admin
from .models import States, Lga, Ward, PollingUnit, AnnouncedPuResults, AnnouncedLgaResults, Party

@admin.register(States)
class StatesAdmin(admin.ModelAdmin):
    list_display = ['state_id', 'state_name']

@admin.register(Lga)
class LgaAdmin(admin.ModelAdmin):
    list_display = ['uniqueid', 'lga_id', 'lga_name', 'state_id']
    list_filter = ['state_id']

@admin.register(Ward)
class WardAdmin(admin.ModelAdmin):
    list_display = ['uniqueid', 'ward_id', 'ward_name', 'lga_id']
    list_filter = ['lga_id']

@admin.register(PollingUnit)
class PollingUnitAdmin(admin.ModelAdmin):
    list_display = ['uniqueid', 'polling_unit_id', 'polling_unit_name', 'ward_id', 'lga_id']
    list_filter = ['lga_id', 'ward_id']
    search_fields = ['polling_unit_name']

@admin.register(AnnouncedPuResults)
class AnnouncedPuResultsAdmin(admin.ModelAdmin):
    list_display = ['result_id', 'polling_unit_uniqueid', 'party_abbreviation', 'party_score']
    list_filter = ['party_abbreviation']

@admin.register(AnnouncedLgaResults)
class AnnouncedLgaResultsAdmin(admin.ModelAdmin):
    list_display = ['result_id', 'lga_name', 'party_abbreviation', 'party_score']
    list_filter = ['lga_name', 'party_abbreviation']

@admin.register(Party)
class PartyAdmin(admin.ModelAdmin):
    list_display = ['partyid', 'partyname']