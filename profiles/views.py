from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.models import User

from profiles.models import StudentProfile


# ========================
# REGISTER
# ========================
def register_user(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1
        )

        # 🔑 AUTO CREATE PROFILE
        StudentProfile.objects.create(user=user)

        messages.success(request, "Account created successfully. Please login.")
        return redirect('login')

    return render(request, 'profiles/register.html')


# ========================
# LOGIN
# ========================
def login_user(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')

        messages.error(request, "Invalid username or password")
        return redirect('login')

    return render(request, 'profiles/login.html')



# ========================
# LOGOUT
# ========================
@login_required
def logout_user(request):
    logout(request)
    return redirect('login')


# ========================
# DASHBOARD
# ========================
@login_required
def dashboard(request):
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    return render(request, 'profiles/dashboard.html', {'profile': profile})


# ========================
# EDIT OWN PROFILE
# ========================
@login_required
@login_required
def edit_profile(request):
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        profile.contact_number = request.POST.get('contact_number')
        profile.designation = request.POST.get('designation')
        profile.factory_name = request.POST.get('factory_name')
        profile.security_question = request.POST.get('security_question')
        profile.security_answer = request.POST.get('security_answer')
        profile.save()

        messages.success(request, "Profile updated successfully")
        return redirect('dashboard')

    return render(request, 'profiles/edit_profile.html', {'profile': profile})

# ========================
# ADMIN: ADD USER
# ========================
@login_required
def add_user(request):
    if not request.user.is_superuser:
        messages.error(request, "Only admin can add users")
        return redirect('dashboard')

    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('add_user')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        StudentProfile.objects.create(user=user)

        messages.success(request, "User added successfully")
        return redirect('all_users')
    
    return render(request, 'profiles/forgot_password.html')

@login_required
def delete_profile(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    if request.method == 'POST':
        user = request.user
        user.delete()  # Deletes both User and linked profile
        return redirect('login')
    return render(request, 'profiles/delete_profile.html', {'profile': profile})

# forgot password view
def forgot_password(request):
    if request.method == "POST":
        username = request.POST.get("username")

        try:
            User.objects.get(username=username)
            request.session['reset_username'] = username  # store temporarily
            return redirect('reset_password')
        except User.DoesNotExist:
            return render(request, 'profiles/forgot_password.html', {
                'error': 'Username not found'
            })

    return render(request, 'profiles/forgot_password.html')


# reset password view
from django.contrib import messages
from django.contrib.auth import authenticate, login

def reset_password(request):
    username = request.session.get('reset_username')

    if not username:
        messages.error(request, "Session expired. Please try again.")
        return redirect('forgot_password')

    if request.method == "POST":
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            return render(request, 'profiles/reset_password.html', {
                'error': 'Passwords do not match'
            })

        # Get the user
        user = User.objects.get(username=username)
        user.set_password(password)  # reset password
        user.save()

        # Clear the session
        del request.session['reset_username']

        # ✅ Auto login the user immediately
        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, "Password reset successfully. You are now logged in.")
            return redirect('dashboard')

        messages.success(request, "Password reset successfully. Please login now.")
        return redirect('login')

    return render(request, 'profiles/reset_password.html')



#
# ========================
# ALL USERS
# ========================
@login_required
def all_users(request):
    profiles = StudentProfile.objects.select_related('user').all()
    return render(request, 'profiles/all_users.html', {
        'profiles': profiles
    })
# ========================