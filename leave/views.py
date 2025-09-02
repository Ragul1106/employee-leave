from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import LeaveRequest
from .forms import LeaveRequestForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.views import View


from django.db.models import Count, Q
from django.views.generic import TemplateView

from django.db.models import Q

class LeaveSuperDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = LeaveRequest
    template_name = "leave/leave_confirm_delete.html"
    success_url = reverse_lazy('leave-list')

    def test_func(self):
        return self.request.user.is_superuser  


class LeaveListView(LoginRequiredMixin, View):
    def get(self, request):
        user = request.user

        if user.is_superuser:
            leaves = LeaveRequest.objects.all()
        elif user.is_staff:
            leaves = LeaveRequest.objects.filter(Q(employee__is_staff=False) | Q(employee=user))
        else:
            leaves = LeaveRequest.objects.filter(employee=user)

        context = {'leaves': leaves}
        return render(request, 'leave/leave_list.html', context)



# Create leave
class LeaveCreateView(LoginRequiredMixin, CreateView):
    model = LeaveRequest
    form_class = LeaveRequestForm
    template_name = "leave/leave_form.html"
    success_url = reverse_lazy('leave-list')

    def form_valid(self, form):
        form.instance.employee = self.request.user
        return super().form_valid(form)

# Update leave (only by employee if pending, HR or superuser can override)
class LeaveUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = LeaveRequest
    form_class = LeaveRequestForm
    template_name = "leave/leave_form.html"
    success_url = reverse_lazy('leave-list')

    def test_func(self):
        leave = self.get_object()
        user = self.request.user
        if user.is_superuser:
            return True
        if user.is_staff:
            return True
        return leave.employee == user and leave.status == 'Pending'

# Delete leave
class LeaveDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = LeaveRequest
    template_name = "leave/leave_confirm_delete.html"
    success_url = reverse_lazy('leave-list')

    def test_func(self):
        leave = self.get_object()
        user = self.request.user
        return user.is_superuser or (leave.employee == user and leave.status == 'Pending')

# Approve/Reject leave (HR only)
from django.views import View
class LeaveApproveRejectView(LoginRequiredMixin, UserPassesTestMixin, View):
    def post(self, request, pk, action):
        leave = LeaveRequest.objects.get(pk=pk)
        if action == 'approve':
            leave.status = 'Approved'
        elif action == 'reject':
            leave.status = 'Rejected'
        leave.save()
        return redirect('leave-list')

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "leave/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        if user.is_superuser:
            leaves = LeaveRequest.objects.all()
        elif user.is_staff:
            leaves = LeaveRequest.objects.filter(Q(employee__is_staff=False) | Q(employee=user))
        else:
            leaves = LeaveRequest.objects.filter(employee=user)

        context['total'] = leaves.count()
        context['approved'] = leaves.filter(status='Approved').count()
        context['rejected'] = leaves.filter(status='Rejected').count()
        context['pending'] = leaves.filter(status='Pending').count()
        context['leaves'] = leaves
        return context



def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})
