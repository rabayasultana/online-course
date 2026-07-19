from django.shortcuts import render, redirect
from django.db.models import Avg, Count
from .models import Course, Student
from django.db import connection
from django.contrib.auth.models import User
from .forms import StudentRegistrationForm, StudentLoginForm
from datetime import date
from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Enrollment
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout

def home(request):
    return render(request, 'courses/base.html')

def query_results(request):
    # 1. Courses with instructor
    courses = Course.objects.select_related("instructor")

    # 2. Students with enrolled courses
    students = Student.objects.prefetch_related("enrollment_set__course")

    # 3. Average rating and total enrollments
    course_stats = Course.objects.annotate(
        average_rating=Avg("reviews__rating"),
        total_enrollments=Count("enrollment")
    )

    # 4. Top 5 highest-rated courses
    top_courses = Course.objects.annotate(
        average_rating=Avg("reviews__rating")
    ).order_by("-average_rating")[:5]

    # 5. Raw SQL
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT student_id, COUNT(course_id) AS total_courses
            FROM courses_enrollment
            GROUP BY student_id
            HAVING COUNT(course_id) > 3;
        """)
        raw_sql_results = cursor.fetchall()

    context = {
        "courses": courses,
        "students": students,
        "course_stats": course_stats,
        "top_courses": top_courses,
        "raw_sql_results": raw_sql_results,
    }

    return render(request, "courses/query_results.html", context)


def register(request):

    if request.method == "POST":

        form = StudentRegistrationForm(request.POST)

        if form.is_valid():

            user = User.objects.create_user(
                username=form.cleaned_data["username"],
                first_name=form.cleaned_data["first_name"],
                last_name=form.cleaned_data["last_name"],
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password"],
            )

            Student.objects.create(
                user=user,
                enrolled_date=date.today()
            )

            messages.success(
                request,
                "Registration successful! Please login."
            )

            return redirect("login")

    else:

        form = StudentRegistrationForm()

    return render(
        request,
        "courses/register.html",
        {"form": form}
    )
    

def login_view(request):

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":

        form = StudentLoginForm(request, data=request.POST)

        if form.is_valid():

            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")

            user = authenticate(
                request,
                username=username,
                password=password,
            )

            if user is not None:

                login(request, user)

                messages.success(
                    request,
                    f"Welcome, {user.first_name or user.username}!"
                )

                return redirect("home")

        messages.error(
            request,
            "Invalid username or password."
        )

    else:

        form = StudentLoginForm()

    return render(
        request,
        "courses/login.html",
        {
            "form": form
        }
    )
    
    
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect("login")
  
    
class MyEnrollmentsView(LoginRequiredMixin, ListView):
    model = Enrollment
    template_name = "courses/my_enrollments.html"
    context_object_name = "enrollments"

    def get_queryset(self):
        return Enrollment.objects.filter(
            student__user=self.request.user
        )