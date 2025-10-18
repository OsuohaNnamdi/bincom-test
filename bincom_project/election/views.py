# election/views.py
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.db.models import Sum, Q
from django.db import connection
from .models import PollingUnit, Lga, Ward, AnnouncedPuResults, Party

def polling_unit_result(request, polling_unit_id=None):
    """Question 1: Display result for individual polling unit"""
    polling_unit = None
    results = []
    
    if polling_unit_id:
        # Get polling unit by uniqueid (primary key)
        polling_unit = get_object_or_404(PollingUnit, uniqueid=polling_unit_id)
        # Get results for this polling unit using polling_unit_uniqueid
        results = AnnouncedPuResults.objects.filter(
            polling_unit_uniqueid=str(polling_unit.uniqueid)
        ).order_by('-party_score')
    
    # Get all polling units for the dropdown
    polling_units = PollingUnit.objects.all().order_by('polling_unit_name')
    
    context = {
        'polling_unit': polling_unit,
        'results': results,
        'polling_units': polling_units,
        'selected_unit_id': polling_unit_id,
    }
    return render(request, 'election/polling_unit_result.html', context)

def lga_result(request):
    """Question 2: Display summed total results for all polling units in an LGA"""
    lga_id = request.GET.get('lga_id')
    lga_results = []
    lga_name = ""
    
    if lga_id:
        lga = get_object_or_404(Lga, uniqueid=lga_id)
        lga_name = lga.lga_name
        
        # Get all polling units in this LGA
        polling_units = PollingUnit.objects.filter(lga_id=lga.lga_id)
        
        if polling_units.exists():
            # Get polling unit uniqueids
            pu_uniqueids = [str(pu.uniqueid) for pu in polling_units]
            
            # Get results for all polling units in this LGA and aggregate by party
            lga_results = AnnouncedPuResults.objects.filter(
                polling_unit_uniqueid__in=pu_uniqueids
            ).values('party_abbreviation').annotate(
                total_score=Sum('party_score')
            ).order_by('-total_score')
    
    # Get all LGAs for the dropdown
    lgas = Lga.objects.all().order_by('lga_name')
    
    context = {
        'lga_results': lga_results,
        'lgas': lgas,
        'selected_lga_id': lga_id,
        'lga_name': lga_name,
    }
    return render(request, 'election/lga_result.html', context)

def new_polling_unit(request):
    """Question 3: Store results for all parties for a new polling unit"""
    if request.method == 'POST':
        try:
            # Process form submission
            ward = get_object_or_404(Ward, uniqueid=request.POST.get('ward'))
            lga = get_object_or_404(Lga, uniqueid=request.POST.get('lga'))
            
            # Get the next polling_unit_id
            with connection.cursor() as cursor:
                cursor.execute("SELECT MAX(polling_unit_id) FROM polling_unit")
                max_id = cursor.fetchone()[0] or 0
                next_polling_unit_id = max_id + 1
            
            # Create new polling unit
            new_pu = PollingUnit.objects.create(
                polling_unit_id=next_polling_unit_id,
                polling_unit_name=request.POST.get('polling_unit_name'),
                polling_unit_number=request.POST.get('polling_unit_number'),
                polling_unit_description=request.POST.get('polling_unit_description'),
                ward_id=ward.ward_id,
                lga_id=lga.lga_id,
                uniquewardid=ward.ward_id,
                entered_by_user=request.user.username if request.user.is_authenticated else 'Anonymous'
            )
            
            # Save results for all parties
            parties = Party.objects.all()
            for party in parties:
                party_score = request.POST.get(f'party_{party.partyid}')
                if party_score and party_score.isdigit():
                    AnnouncedPuResults.objects.create(
                        polling_unit_uniqueid=str(new_pu.uniqueid),
                        party_abbreviation=party.partyid,
                        party_score=int(party_score),
                        entered_by_user=request.user.username if request.user.is_authenticated else 'Anonymous'
                    )
            
            return render(request, 'election/success.html', {
                'message': 'Polling unit and results saved successfully!',
                'polling_unit_id': new_pu.uniqueid
            })
            
        except Exception as e:
            return render(request, 'election/error.html', {
                'message': f'Error saving polling unit: {str(e)}'
            })
    
    # GET request - show form
    lgas = Lga.objects.all().order_by('lga_name')
    parties = Party.objects.all()
    
    context = {
        'lgas': lgas,
        'parties': parties,
    }
    return render(request, 'election/new_polling_unit.html', context)

def get_wards(request):
    """AJAX view to get wards for selected LGA"""
    lga_id = request.GET.get('lga_id')
    if lga_id:
        lga = get_object_or_404(Lga, uniqueid=lga_id)
        wards = Ward.objects.filter(lga_id=lga.lga_id).order_by('ward_name')
    else:
        wards = Ward.objects.none()
    
    ward_options = '<option value="">Select Ward</option>'
    for ward in wards:
        ward_options += f'<option value="{ward.uniqueid}">{ward.ward_name}</option>'
    
    return JsonResponse({'wards': ward_options})

def test_connection(request):
    """Test database connection and data"""
    try:
        polling_units_count = PollingUnit.objects.count()
        pu_results_count = AnnouncedPuResults.objects.count()
        lgas_count = Lga.objects.count()
        wards_count = Ward.objects.count()
        
        return JsonResponse({
            'status': 'success',
            'polling_units': polling_units_count,
            'pu_results': pu_results_count,
            'lgas': lgas_count,
            'wards': wards_count,
        })
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        })
        
def inspect_database(request):
    """View to inspect actual database structure"""
    with connection.cursor() as cursor:
        # Get all tables
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        tables = cursor.fetchall()
        
        table_info = {}
        for table in tables:
            table_name = table[0]
            cursor.execute(f"""
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns 
                WHERE table_name = '{table_name}'
                ORDER BY ordinal_position
            """)
            columns = cursor.fetchall()
            table_info[table_name] = columns
    
    return JsonResponse({'tables': table_info})

def check_tables(request):
    """Check what tables actually exist in the database"""
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        tables = [table[0] for table in cursor.fetchall()]
    
    return JsonResponse({'existing_tables': tables})