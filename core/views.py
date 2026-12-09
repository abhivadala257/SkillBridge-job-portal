from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from django.db import IntegrityError
from django.contrib.auth import authenticate,login
from django.shortcuts import redirect
from django.http import HttpResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import csrf_exempt

from .models import (
    Job,
    JobSeeker,
    UserProfile,
    JobApplication
)


# =====================================
# HOME
# =====================================

def home(request):
    return render(request, 'core/home.html')


# =====================================
# COMMON REGISTRATION
# =====================================

def create_account(request, user_type=None):

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        selected_type = user_type or request.POST.get('user_type', '')

        if not username or not email or not password:
            messages.error(request, 'Please fill all fields.')
            return render(request, 'core/register.html')

        if selected_type not in ['Job Seeker', 'Job Giver']:
            messages.error(request, 'Please select account type.')
            return render(request, 'core/register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'core/register.html')

        if User.objects.filter(email__iexact=email).exists():
            messages.error(request, 'Email already registered.')
            return render(request, 'core/register.html')

        try:
            validate_password(password)
        except ValidationError as error:
            for msg in error.messages:
                messages.error(request, msg)
            return render(request, 'core/register.html')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        UserProfile.objects.update_or_create(
            user=user,
            defaults={'user_type': selected_type}
        )

        if selected_type == 'Job Seeker':
            JobSeeker.objects.get_or_create(user=user)

        login(request, user)

        messages.success(request, 'Account created successfully!')

        return redirect('dashboard')

    return render(request, 'core/register.html')


# =====================================
# JOB SEEKER REGISTER
# =====================================

def register(request):
    return create_account(request, 'Job Seeker')


# =====================================
# JOB GIVER REGISTER
# =====================================

def hire(request):
    return create_account(request, 'Job Giver')


# =====================================
# DASHBOARD
# =====================================

@login_required
def dashboard(request):

    profile, created = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={'user_type': 'Job Seeker'}
    )

    total_jobs = Job.objects.count()

    total_applications = 0
    my_jobs = 0

    if profile.user_type == 'Job Seeker':
       my_applications_count = JobApplication.objects.filter(
    applicant=request.user
).count()

    elif profile.user_type == 'Job Giver':
        my_jobs = Job.objects.filter(
            posted_by=request.user
        ).count()

    return render(request, 'core/dashboard.html', {
        'profile': profile,
        'total_jobs': total_jobs,
        'total_applications': total_applications,
        'my_jobs': my_jobs
    })


# =====================================
# JOB LIST
# =====================================

@login_required
def job_list(request):

    jobs = Job.objects.all().order_by('-id')

    search = request.GET.get('search', '').strip()

    if search:
        jobs = jobs.filter(title__icontains=search)

    return render(request, 'core/jobs_list.html', {
        'jobs': jobs,
        'search': search
    })


# =====================================
# JOB DETAILS
# =====================================

@login_required
def job_detail(request, job_id):

    job = get_object_or_404(Job, id=job_id)

    already_applied = False

    try:
        seeker = JobSeeker.objects.get(user=request.user)

        already_applied = JobApplication.objects.filter(
            job=job,
            applicant=seeker
        ).exists()

    except JobSeeker.DoesNotExist:
        pass

    return render(request, 'job_detail.html', {
        'job': job,
        'already_applied': already_applied
    })


# =====================================
# CREATE JOB
# =====================================
@login_required
def create_job(request):
    profile, created = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={'user_type': 'Job Giver'}
    )

    if profile.user_type != 'Job Giver':
        messages.error(request, "Only Job Givers can post jobs.")
        return redirect('dashboard')

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()

        # Accept both field names for compatibility
        job_type = (
            request.POST.get('job_type')
            or request.POST.get('category')
            or ''
        ).strip()

        location = request.POST.get('location', '').strip()
        salary = request.POST.get('salary', '').strip()

        if not all([title, description, job_type, location]):
            messages.error(
                request,
                "Please fill Title, Description, Job Type and Location."
            )
            return render(request, 'core/create_job.html')

        Job.objects.create(
            title=title,
            description=description,
            job_type=job_type,
            location=location,
            salary=salary,
            posted_by=request.user
        )

        messages.success(request, "Job published successfully!")
        return redirect('job_list')

    return render(request, 'core/create_job.html')

# =====================================
# POST JOB
# =====================================

@login_required
def post_job(request):
    return create_job(request)


# =====================================
# APPLY FOR JOB
# =====================================

@login_required
def apply_job(request, job_id):

    job = get_object_or_404(Job, id=job_id)

    profile = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={'user_type': 'Job Seeker'}
    )[0]

    if profile.user_type != 'Job Seeker':
        messages.error(request, 'Only Job Seekers can apply for jobs.')
        return redirect('job_list')

    seeker, created = JobSeeker.objects.get_or_create(
        user=request.user
    )

    existing_application = JobApplication.objects.filter(
        job=job,
        applicant=request.user
    ).exists()

    if existing_application:
        messages.warning(request, 'You have already applied for this job.')
        return redirect('my_applications')

    try:
        JobApplication.objects.create(
            job=job,
            applicant=request.user
        )

        messages.success(
            request,
            'Your job application submitted successfully!'
        )

    except IntegrityError:
        messages.warning(
            request,
            'You have already applied for this job.'
        )

    return redirect('my_applications')


# =====================================
# MY APPLICATIONS
# =====================================

@login_required
def my_applications(request):

    try:
        seeker = JobSeeker.objects.get(user=request.user)

        applications = JobApplication.objects.filter(
            applicant=request.user
        ).select_related('job').order_by('-applied_at')

    except JobSeeker.DoesNotExist:
        applications = JobApplication.objects.none()

    return render(request, 'my_applications.html', {
        'applications': applications
    })


# =====================================
# JOB GIVER - MY POSTED JOBS
# =====================================

@login_required
def my_jobs(request):

    jobs = Job.objects.filter(
        posted_by=request.user
    ).order_by('-id')

    return render(request, 'core/my_jobs.html', {
        'jobs': jobs
    })


# =====================================
# VIEW JOB APPLICANTS
# =====================================

@login_required
def applicants_list(request, job_id):

    job = get_object_or_404(
        Job,
        id=job_id,
        posted_by=request.user
    )

    applications = JobApplication.objects.filter(
        job=job
    ).select_related('applicant').order_by('-applied_at')

    return render(request, 'core/applicants.html', {
        'job': job,
        'applications': applications
    })


# =====================================
# ACCEPT / REJECT APPLICATION
# =====================================
# =====================================
# ACCEPT / REJECT APPLICATION
# =====================================

@login_required
def update_application_status(request, application_id, status):

    application = get_object_or_404(
        JobApplication,
        id=application_id,
        job__posted_by=request.user
    )

    if request.method == 'POST':

        if status not in ['Accepted', 'Rejected']:
            messages.error(request, 'Invalid application status.')
            return redirect(
                'applicants_list',
                job_id=application.job.id
            )

        application.status = status
        application.save(update_fields=['status'])

        messages.success(
            request,
            f'Application {status.lower()} successfully.'
        )

    return redirect(
        'applicants_list',
        job_id=application.job.id
    )



# =====================================
# PROFILE
# =====================================

@login_required
def profile(request):

    profile, created = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={'user_type': 'Job Seeker'}
    )

    seeker = None

    if profile.user_type == 'Job Seeker':
        seeker, created = JobSeeker.objects.get_or_create(
            user=request.user
        )

    return render(request, 'core/profile.html', {
        'profile': profile,
        'seeker': seeker
    })
@login_required
def edit_profile(request):

    profile, created = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={'user_type': 'Job Seeker'}
    )

    seeker = None

    if profile.user_type == 'Job Seeker':
        seeker, created = JobSeeker.objects.get_or_create(
            user=request.user
        )

    if request.method == 'POST':

        request.user.email = request.POST.get('email', '').strip()
        request.user.save()

        profile.phone = request.POST.get('phone', '').strip()
        profile.save()

        if seeker:
            seeker.qualification = request.POST.get('qualification', '').strip()
            seeker.skills = request.POST.get('skills', '').strip()
            seeker.experience = request.POST.get('experience', '').strip()

            if request.FILES.get('resume'):
                seeker.resume = request.FILES['resume']

            seeker.save()

        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')

    return render(request, 'core/edit_profile.html', {
        'profile': profile,
        'seeker': seeker
    })

# =====================================
# LOGOUT
# =====================================

@login_required
def user_logout(request):

    logout(request)

    return redirect('home')
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Job, JobApplication


@login_required
def job_detail(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    already_applied = JobApplication.objects.filter(
        job=job,
        applicant=request.user
    ).exists()

    return render(request, 'job_detail.html', {
        'job': job,
        'already_applied': already_applied
    })


@login_required
def apply_job(request, job_id):
    if request.method == 'POST':
        job = get_object_or_404(Job, id=job_id)

        application, created = JobApplication.objects.get_or_create(
            job=job,
            applicant=request.user
        )

        if created:
            messages.success(request, 'Application submitted successfully!')
        else:
            messages.info(request, 'You have already applied for this job.')

    return redirect('my_applications')


@login_required
def my_applications(request):
    applications = JobApplication.objects.filter(
        applicant=request.user
    ).select_related('job')

    return render(request, 'my_applications.html', {
        'applications': applications
    })


@login_required
def employer_applications(request):
    applications = JobApplication.objects.filter(
        job__posted_by=request.user
    ).select_related('job', 'applicant')

    return render(request, 'core/view_applications.html', {
        'applications': applications
    })



from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login
from django.http import HttpResponse
from django.middleware.csrf import get_token
from django.shortcuts import redirect
from django.urls import NoReverseMatch, reverse
from django.views.decorators.csrf import csrf_exempt
@csrf_exempt
def login_view(request):
    User = get_user_model()

    if request.method == "POST":
        identifier = (request.POST.get("username") or "").strip()
        password = request.POST.get("password") or ""

        matched_user = (
            User.objects.filter(username__iexact=identifier).first()
            or User.objects.filter(email__iexact=identifier).first()
        )

        login_username = matched_user.username if matched_user else identifier

        user = authenticate(
            request,
            username=login_username,
            password=password
        )

        if user is not None:
            login(request, user)
            try:
                return redirect(reverse("dashboard"))
            except NoReverseMatch:
                return redirect("/")
        else:
            messages.error(
                request,
                "Invalid username/email or password. Please try again."
            )

    return render(request, "login.html")