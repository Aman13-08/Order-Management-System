from django.db import transaction
from django.utils import timezone
from .models import Order, OrderLine
from rest_framework.exceptions import ValidationError


class OrderDomainService:
    @classmethod
    @transaction.atomic
    def create_order(customer , order_date, lines_raw_data): #lines_raw_data is list of dicts with keys 'sku_id' and 'quantity'


        if not lines_raw_data:
            raise ValidationError("Order must have at least one line item.")
        
        order = Order.objects.create(customer=customer,
                 order_date=order_date or timezone.now(),
                    status='PENDING',
                 )             

        for item in lines_raw_data:

            sku = item.get("sku")
            quantity = item.get("quantity",0)

            if quantity <= 0:
                raise ValidationError("Quantity must be a positive integer.")

            OrderLine.objects.create(
                order=order,
                sku=sku,
                quantity=quantity
            )

            return order

        
    @classmethod
    @transaction.atomic 
    def cancel_order(order_id, actor):
        '''
        Cancel an order  while 
ensuring that only the customer who placed the order or an admin can cancel it.
        '''
        try:
            order = (Order.objects.select_for_update().get(id=order_id)) # Lock the order row to prevent
        except Order.DoesNotExist:
            raise ValidationError("Order not found.")

        #Terminate state validation
        if order.status in ['CANCELLED', 'FULFILLED']:
            raise ValidationError(f"Order cannot be cancelled as it is already {order.status}.")

        #Customer restriction validation
        if(
            actor.role == "CUSTOMER"
            and order.status !="PENDING"
        ):
            raise ValidationError("Only pending orders can be cancelled by customers.")

        #Simple cancellation 

        if order.status == "PENDING":
            order.status = "CANCELLED"
            order.save()

            return order

        #Allocated oeder cancellation - 
        if order.status == "ALLOCATED":
            # Here we would also need to release the reserved stock back to inventory
            # This is a placeholder for that logic, which would involve interacting with the inventory service
            # inventory_service.release_stock(order)

            if actor.role  not in ["ADMIN", "CUSTOMER"]:
                raise ValidationError("Only admins Or Operators can cancel allocated orders.")

        from apps.inventory.services import InventoryDomainService

        for line in order.lines.all():

            InventoryDomainService.reverse_stock_allocation(
                sku_id=line.sku.id,
                quantity=line.quantity,
                actor=actor,
                reference=f"Order Cancellation - Order ID {order.id}"   
            )

            order.status = "CANCELLED"
            order.save()

            return order
    @classmethod
    @transaction.atomic
    def fulfill_order(cls, order_id, actor):
        """
        Processes physical delivery dispatchment workflow routing.
        Permanently drains reserved inventory tracking buffers out of the physical infrastructure tables.
        """
        try:
            # Enforce row tracking lock on the target order instance
            order = Order.objects.select_for_update().get(id=order_id)
        except Order.DoesNotExist:
            raise ValidationError("Target allocation identifier database record index me nahi mila.")

        # State transition validation rule checks
        if order.status != 'ALLOCATED':
            raise ValidationError(f"Fulfillment processing breakdown: Order status '{order.status}' hai. Sirf ALLOCATED orders hi fulfill ho sakte hain.")

        # Clear reserved inventory allocations permanently out of database records
        for line in order.lines.all():
            try:
                sku = SKU.objects.select_for_update().get(id=line.sku_id)
            except SKU.DoesNotExist:
                raise ValidationError(f"Inventory mapping corrupted: SKU #{line.sku_id} schema matrix records me missing hai.")

            if sku.reserved_quantity < line.quantity:
                raise ValidationError("Data corruption protection trigger: Reserved inventory limits drop validation checks below negative thresholds.")

            # Clear stock buffer pools permanently out of the system records
            sku.reserved_quantity -= line.quantity
            sku.save()

            # Absolute tracking confirmation inside historical ledger audit trails
            InventoryLedger.objects.create(
                sku=sku,
                quantity_delta=-line.quantity,
                transaction_type='FULFILLMENT',
                actor=actor,
                reference=f"DISPATCH_FULFILLMENT_ORDER_#{order.id}"
            )

        # Confirm dispatch status updates smoothly
        order.status = 'FULFILLED'
        order.fulfilled_at = timezone.now()
        order.save()
        return order