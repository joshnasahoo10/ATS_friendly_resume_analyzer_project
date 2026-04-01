from django.db import models

class Resume(models.Model):

    name = models.CharField(max_length=200)

    resume_file = models.FileField(upload_to='resumes/')

    ats_result = models.CharField(max_length=100, null=True)

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


