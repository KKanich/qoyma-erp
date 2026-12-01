"""Physical stock counts and the inventory audit trail."""
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods

from .adjustments import StockChanged, post_adjustment, products_with_stock_version
from .decorators import role_required
from .excel_export import build_inventory_workbook
from .forms import StockCountForm
from .models import StockMovement


@role_required('Manager', 'Admin')
@require_http_methods(['GET', 'POST'])
def adjust_stock(request, pk):
    mode = request.GET.get('mode', 'count')
    if mode not in StockCountForm.quantity_labels:
        raise Http404('Unknown adjustment type.')
    product = get_object_or_404(products_with_stock_version(), pk=pk)
    form = StockCountForm(request.POST if request.method == 'POST' else None, mode=mode, initial={
        'expected': product.quantity, 'last_movement': product.last_move,
    })
    stale = False
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        try:
            movement = post_adjustment(
                product, expected=data['expected'], last_movement=data['last_movement'],
                after=data['after'], reason=data['reason'], actor=request.user,
            )
        except StockChanged:
            stale = True
            form.add_error(None, 'Stock changed since this count was opened. Reload the page and check the stock again.')
        else:
            messages.success(request, f'Adjustment #{movement.pk} saved for {product.name}. '
                                      f'{movement.before:.2f} → {movement.after:.2f} ({movement.change:+.2f}).')
            return redirect('inventory_audit')
    return render(request, 'store/adjust_stock.html', {
        'product': product, 'form': form, 'mode': mode, 'stale': stale,
    })


def movement_rows():
    return StockMovement.objects.select_related('sale_item', 'receipt_item')


@role_required('Manager', 'Admin')
@require_GET
def inventory_audit(request):
    page = Paginator(movement_rows().order_by('-pk'), 50).get_page(request.GET.get('page'))
    return render(request, 'store/inventory_audit.html', {'page': page})


@role_required('Manager', 'Admin')
@require_GET
def inventory_xlsx(request):
    workbook = build_inventory_workbook(movement_rows().order_by('pk').iterator())
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="inventory_audit_{timezone.localdate()}.xlsx"'
    workbook.save(response)
    return response
