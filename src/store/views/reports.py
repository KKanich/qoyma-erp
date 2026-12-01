import csv
from datetime import date

from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from store.views.decorators import role_required
from store.reporting.excel import build_sales_workbook
from ..models import Sale, SaleItem
from store.reporting.sales import daily_sales_summary, sales_rows


def _report_day(request):
    """Day from ?day=YYYY-MM-DD; today if missing, wrong or in the future."""
    today = timezone.localdate()
    try:
        day = date.fromisoformat(request.GET.get('day', ''))
    except ValueError:
        return today
    return min(day, today)


@role_required('Manager', 'Admin')
def report_page(request):
    """Daily sales report dashboard for the manager (AC-D1..AC-D8, AC-D11)."""
    summary = daily_sales_summary(_report_day(request))
    return render(request, 'store/report.html',
                  {'s': summary, 'today': timezone.localdate()})


@role_required('Manager', 'Admin')
def report_csv(request):
    """Download the chosen day's sales as a CSV file (AC-D9, AC-D10)."""
    day = _report_day(request)
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="sales_{day}.csv"'
    response.write('\ufeff')  # so Excel shows Kazakh/Russian letters correctly
    writer = csv.writer(response)
    writer.writerow(['sale_id', 'time', 'cashier', 'product', 'qty',
                     'unit_price', 'subtotal', 'payment'])
    items = (SaleItem.objects.filter(sale__created_at__date=day)
             .select_related('sale', 'sale__cashier', 'product')
             .order_by('sale__created_at', 'id'))
    for item in items:
        writer.writerow([
            item.sale.id,
            timezone.localtime(item.sale.created_at).strftime('%H:%M'),
            item.sale.cashier.username,
            item.product.name,
            item.quantity,
            item.unit_price,
            item.subtotal,
            item.sale.payment_method,
        ])
    return response


@role_required('Manager', 'Admin')
def report_xlsx(request):
    """Download the chosen day's report as a formatted Excel file (fixes UAT defect D-01)."""
    summary = daily_sales_summary(_report_day(request))
    workbook = build_sales_workbook(summary, sales_rows(summary['day']), dict(Sale.PAYMENT_CHOICES))
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="sales_{summary["day"]}.xlsx"'
    workbook.save(response)
    return response
