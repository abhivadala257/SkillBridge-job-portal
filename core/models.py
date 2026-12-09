from django.db import models
from django.conf import settings


# 1. USER PROFILE
class UserProfile(models.Model):

    USER_TYPES = [
        ('Job Seeker', 'Job Seeker'),
        ('Job Giver', 'Job Giver'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='user_profile'
    )

    user_type = models.CharField(
        max_length=20,
        choices=USER_TYPES,
        default='Job Seeker'
    )

    phone = models.CharField(
        max_length=15,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} - {self.user_type}'


# 2. JOB SEEKER DETAILS
class JobSeeker(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='job_seeker',
        null=True,
        blank=True
    )

    phone = models.CharField(
        max_length=15,
        blank=True
    )

    qualification = models.CharField(
        max_length=150,
        blank=True
    )

    skills = models.TextField(
        blank=True
    )

    experience = models.CharField(
        max_length=100,
        blank=True
    )

    resume = models.FileField(
        upload_to='resumes/',
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username


# 3. JOB DETAILS
class Job(models.Model):

    title = models.CharField(max_length=200)

    description = models.TextField()

    job_type = models.CharField(
        max_length=100
    )

    location = models.CharField(
        max_length=200
    )

    salary = models.CharField(
        max_length=100
    )

    posted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='posted_jobs'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# 4. JOB APPLICATION
class JobApplication(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Accepted', 'Accepted'),
        ('Rejected', 'Rejected'),
    ]

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='applications'
    )

    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='job_applications'
    )

    applied_at = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    class Meta:
        unique_together = ('job', 'applicant')

    def __str__(self):
        return f'{self.applicant.username} - {self.job.title}'