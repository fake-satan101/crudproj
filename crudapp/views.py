from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import View, ListView, DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.utils.safestring import mark_safe

from .models import Employee, Organization
from .forms import EmployeeCreationForm, EmployeeUpdateForm, OrganizationForm


# ------------------ TIMED MESSAGE HELPER ------------------

def timed_message(message, seconds=3, color="lightgreen", text_color="black"):
    """Return HTML + JS for an auto-disappearing message."""
    html = f"""
    <div id="timed-msg" style="padding:10px;background:{color};color:{text_color};
         border-radius:5px;margin-bottom:10px;">
        {message}
    </div>
    <script>
        setTimeout(function(){{
            let msg = document.getElementById('timed-msg');
            if (msg) {{
                msg.style.transition = "opacity 0.5s ease";
                msg.style.opacity = "0";
                setTimeout(() => msg.remove(), 500);
            }}
        }}, {seconds * 1000});
    </script>
    """
    return mark_safe(html)


# ------------------ AUTH VIEWS ------------------

def Login(request):
    next_url = request.POST.get("next") or request.GET.get("next") or reverse_lazy("crudapp:home")
    alert = None

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        # Authenticate using username or email
        user = authenticate(request, username=username, password=password)
        if user is None:
            try:
                user_obj = User.objects.get(email=username)
                user = authenticate(request, username=user_obj.username, password=password)
            except User.DoesNotExist:
                pass

        if user is not None:
            login(request, user)
            alert = timed_message("✅ Login successful", 3)
            return redirect(next_url)
        else:
            alert = timed_message("❌ Invalid username/email or password", 3, color="#f8d7da", text_color="#721c24")

    return render(request, "login.html", {"next": next_url, "alert": alert})


def Logout(request):
    if not request.user.is_authenticated:
        alert = timed_message("ℹ️ You are not logged in", 3, "#f8d7da", "#721c24")
        return render(request, "home.html", {"alert": alert})
    logout(request)
    alert = timed_message("ℹ️ You have been logged out", 3, "#50AE7FBE", "#000000")
    return render(request, "home.html", {"alert": alert})


def Signup(request):
    alert = None
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if not all([username, email, password, confirm_password]):
            alert = timed_message("❌ All fields are required", 3, "#f8d7da", "#721c24")
            return render(request, "signup.html", {"alert": alert})

        if User.objects.filter(username=username).exists():
            alert = timed_message("❌ Username already exists", 3, "#f8d7da", "#721c24")
            return render(request, "signup.html", {"alert": alert})

        if User.objects.filter(email=email).exists():
            alert = timed_message("❌ Email already exists", 3, "#f8d7da", "#721c24")
            return render(request, "signup.html", {"alert": alert})

        if password != confirm_password:
            alert = timed_message("❌ Passwords do not match", 3, "#f8d7da", "#721c24")
            return render(request, "signup.html", {"alert": alert})

        if len(password) < 8:
            alert = timed_message("❌ Password must be at least 8 characters long", 3, "#f8d7da", "#721c24")
            return render(request, "signup.html", {"alert": alert})

        User.objects.create_user(username=username, password=password, email=email)
        alert = timed_message("✅ Signup successful. Please log in.", 3, "#50AE7FBE", "#000000")
        return render(request, "login.html", {"alert": alert})

    return render(request, "signup.html", {"alert": alert})


# ------------------ EMPLOYEE VIEWS ------------------

class EmployeeListView(ListView):
    model = Employee
    template_name = "employee_list.html"
    context_object_name = "employees"


class EmployeeDetailView(LoginRequiredMixin, DetailView):
    model = Employee
    template_name = "employee_detail.html"
    context_object_name = "employee"
    login_url = reverse_lazy("crudapp:login")


class EmployeeCreateView(LoginRequiredMixin, CreateView):
    model = Employee
    form_class = EmployeeCreationForm
    template_name = "employee_form.html"
    success_url = reverse_lazy("crudapp:employee_list")
    login_url = reverse_lazy("crudapp:login")

    def form_valid(self, form):
        response = super().form_valid(form)
        self.extra_context = {"alert": timed_message(f"✅ Employee '{self.object.first_name} {self.object.last_name}' created successfully!", 3)}
        return response


class EmployeeUpdateView(LoginRequiredMixin, UpdateView):
    model = Employee
    form_class = EmployeeUpdateForm
    template_name = "employee_form.html"
    success_url = reverse_lazy("crudapp:employee_list")
    login_url = reverse_lazy("crudapp:login")

    def form_valid(self, form):
        response = super().form_valid(form)
        self.extra_context = {"alert": timed_message(f"✅ Employee '{self.object.first_name} {self.object.last_name}' updated successfully!", 3)}
        return response


class EmployeeDeleteView(LoginRequiredMixin, DeleteView):
    model = Employee
    template_name = "employee_confirm_delete.html"
    success_url = reverse_lazy("crudapp:employee_list")
    login_url = reverse_lazy("crudapp:login")

    def delete(self, request, *args, **kwargs):
        obj = self.get_object()
        alert = timed_message(f"🗑️ Employee '{obj.first_name} {obj.last_name}' deleted successfully!", 3)
        response = super().delete(request, *args, **kwargs)
        request.session["alert"] = alert
        return response


# ------------------ ORGANIZATION VIEWS ------------------

class OrganizationListView(ListView):
    model = Organization
    template_name = "organization_list.html"
    context_object_name = "organizations"


class OrganizationDetailView(LoginRequiredMixin, DetailView):
    model = Organization
    template_name = "organization_detail.html"
    context_object_name = "organization"
    login_url = reverse_lazy("crudapp:login")


class OrganizationCreateView(LoginRequiredMixin, CreateView):
    model = Organization
    form_class = OrganizationForm
    template_name = "organization_form.html"
    success_url = reverse_lazy("crudapp:organization_list")
    login_url = reverse_lazy("crudapp:login")

    def form_valid(self, form):
        response = super().form_valid(form)
        self.extra_context = {"alert": timed_message(f"✅ Organization '{self.object.name}' created successfully!", 3)}
        return response


class OrganizationUpdateView(LoginRequiredMixin, UpdateView):
    model = Organization
    form_class = OrganizationForm
    template_name = "organization_form.html"
    success_url = reverse_lazy("crudapp:organization_list")
    login_url = reverse_lazy("crudapp:login")

    def form_valid(self, form):
        response = super().form_valid(form)
        self.extra_context = {"alert": timed_message(f"✅ Organization '{self.object.name}' updated successfully!", 3)}
        return response


class OrganizationDeleteView(LoginRequiredMixin, DeleteView):
    model = Organization
    template_name = "organization_confirm_delete.html"
    success_url = reverse_lazy("crudapp:organization_list")
    login_url = reverse_lazy("crudapp:login")

    def delete(self, request, *args, **kwargs):
        obj = self.get_object()
        alert = timed_message(f"🗑️ Organization '{obj.name}' deleted successfully!", 3)
        response = super().delete(request, *args, **kwargs)
        request.session["alert"] = alert
        return response


# ------------------ HOME ------------------

class Hi(View):
    template_name = "home.html"

    def get(self, request):
        alert = request.session.pop("alert", None)  # Show delete alerts
        return render(request, self.template_name, {"alert": alert})
