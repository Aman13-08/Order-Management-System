from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from apps.orders.models import Order
from apps.inventory.models import SKU, InventoryLedger

class AllocationEngineService:

    @classmethod
    @transaction.atomic
    def run_allocation(cls, actor):
        """
        Executes strict FIFO allocation process.
        Applies row locks over target SKU datasets and updates pools safely.
        """
        # 1. Fetch all pending or backordered orders sorted strictly by FIFO timestamp rules
        pending_orders = Order.objects.filter(
            status__in=['PENDING', 'BACKORDERED']
        ).order_by('order_date', 'created_at').prefetch_related('lines__sku')

        if not pending_orders.exists():
            return {"allocated_count": 0, "backordered_count": 0, "detail": "Pipeline clear. No orders pending allocation."}

        allocated_count = 0
        backordered_count = 0

        # 2. Iterate through queue pipeline
        for order in pending_orders:
            can_fulfill_entire_order = True
            locked_skus = {}

            # Phase A: Pessimistic Row Locking over all required SKUs within the current order context
            for line in order.lines.all():
                try:
                    # Capturing item rows via select_for_update to guard multi-thread inventory updates
                    sku_locked = SKU.objects.select_for_update().get(id=line.sku_id)
                    locked_skus[line.sku_id] = sku_locked
                except SKU.DoesNotExist:
                    can_fulfill_entire_order = False
                    break

                # Validate inventory boundaries
                if sku_locked.available_quantity < line.quantity:
                    can_fulfill_entire_order = False

            # Phase B: Allocation execution or shortage skipping strategy shift
            if can_fulfill_entire_order:
                # Deduct from available pool and lock inside reserved buffer pools safely
                for line in order.lines.all():
                    sku = locked_skus[line.sku_id]
                    sku.available_quantity -= line.quantity
                    sku.reserved_quantity += line.quantity
                    sku.save()

                    # Audit track entry inside system ledger
                    InventoryLedger.objects.create(
                        sku=sku,
                        quantity_delta=-line.quantity,
                        transaction_type='ALLOCATION',
                        actor=actor,
                        reference=f"ALLOCATION_ENGINE_ORDER_#{order.id}"
                    )

                # Transition state machine safely
                order.status = 'ALLOCATED'
                order.allocated_at = timezone.now()
                order.save()
                allocated_count += 1
            else:
                # Shortage skipping pattern triggered: Mark order as backordered and step to next queue item
                order.status = 'BACKORDERED'
                order.save()
                backordered_count += 1

        return {
            "allocated_count": allocated_count,
            "backordered_count": backordered_count,
            "detail": f"Allocation process completed successfully. Allocated: {allocated_count}, Backordered: {backordered_count}"
        }