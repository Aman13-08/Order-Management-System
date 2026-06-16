from django.urls import path
from .views import TriggerAllocationView

urlpatterns = [
    path('allocation/run/', TriggerAllocationView.as_view(), name='trigger_allocation'),
]