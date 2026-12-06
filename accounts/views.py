from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm
from django.contrib.auth.models import Group
from .models import InternshipRequest
from .forms import InternshipRequestForm
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST

@login_required
def create_request(request):

    if request.method == 'POST':
        form = InternshipRequestForm(request.POST)

        if form.is_valid():
            internship_request = form.save(commit=False)
            internship_request.student = request.user
            internship_request.save()

            messages.success(
                request,
                'Internship request submitted successfully.'
            )

            return redirect('my_requests')

    else:
        form = InternshipRequestForm()

    return render(
        request,
        'accounts/create_request.html',
        {'form': form}
    )


@login_required
def my_requests(request):

    requests = InternshipRequest.objects.filter(
        student=request.user
    )

    return render(
        request,
        'accounts/my_requests.html',
        {'requests': requests}
    )


@login_required
def review_requests(request):

    if not (
        request.user.groups.filter(name='Lecturer').exists()
        or request.user.is_superuser
    ):
        raise PermissionDenied

    requests = InternshipRequest.objects.all()

    return render(
        request,
        'accounts/review_requests.html',
        {'requests': requests}
    )


@login_required
@require_POST
def update_request_status(request, request_id):

    if not (
        request.user.groups.filter(name='Lecturer').exists()
        or request.user.is_superuser
    ):
        raise PermissionDenied

    internship_request = get_object_or_404(
        InternshipRequest,
        id=request_id
    )

    new_status = request.POST.get('status')

    if new_status in ['Approved', 'Rejected']:
        internship_request.status = new_status
        internship_request.save()

        messages.success(
            request,
            'Request status updated.'
        )

    return redirect('review_requests')

def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            messages.success(
                request,
                f"Welcome back, {user.username}!"
            )

            return redirect('dashboard')
        else:
            messages.error(
                request,
                "Invalid username or password."
            )
    else:
        form = AuthenticationForm()

    return render(
        request,
        'accounts/login.html',
        {'form': form}
    )


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


@login_required
def dashboard(request):

    if request.user.is_superuser or request.user.groups.filter(
        name='Admin'
    ).exists():
        role = 'Admin'

    elif request.user.groups.filter(name='Lecturer').exists():
        role = 'Lecturer'

    else:
        role = 'Student'

    return render(
        request,
        'accounts/dashboard.html',
        {
            'user': request.user,
            'role': role,
        }
    )

@login_required
def lecturer_dashboard(request):
    if not (
        request.user.groups.filter(name='Lecturer').exists()
        or request.user.is_superuser
    ):
        raise PermissionDenied

    return render(
        request,
        'accounts/lecturer_dashboard.html'
    )

@login_required
def profile(request):
    roles = request.user.groups.values_list(
        'name',
        flat=True
    )

    return render(
        request,
        'accounts/profile.html',
        {'roles': roles}
    )


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()

            student_group, created = Group.objects.get_or_create(
                name='Student'
            )

            user.groups.add(student_group)

            messages.success(
                request,
                'Your account has been created.'
            )

            return redirect('login')
    else:
        form = CustomUserCreationForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )