from django.urls import path
from .views import register, LeaveSuperDeleteView, DashboardView, LeaveListView, LeaveCreateView, LeaveUpdateView, LeaveDeleteView, LeaveApproveRejectView

urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),  
    path('register/', register, name='register'),
    
    path('leaves/', LeaveListView.as_view(), name='leave-list'),
    path('leaves/new/', LeaveCreateView.as_view(), name='leave-create'),
    path('leaves/<int:pk>/edit/', LeaveUpdateView.as_view(), name='leave-update'),
    path('leaves/<int:pk>/delete/', LeaveDeleteView.as_view(), name='leave-delete'),
    path('leaves/<int:pk>/<str:action>/', LeaveApproveRejectView.as_view(), name='leave-action'),
    path('leaves/<int:pk>/super-delete/', LeaveSuperDeleteView.as_view(), name='leave-super-delete'),
]
