from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User   

from django.shortcuts import render, redirect
from django.conf import settings

from transformers import AutoTokenizer
from src.model import load_model
from src.inference import infer_resume
from src.resume_parser import extract_text, compute_scores

import os
import json


tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")
model = load_model()


def home(request):
    return render(request, "home.html")


def login_page(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        print(username, password)   # check terminal

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('upload')

    return render(request, "login.html")

@login_required
def upload_resume(request):

    result = None
    chart_data = None

    if request.method == "POST":

        resume = request.FILES.get("resume")
        job_description = request.POST.get("job_description")

        if resume:
            os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
            file_path = os.path.join(settings.MEDIA_ROOT, resume.name)

            with open(file_path, "wb+") as destination:
                for chunk in resume.chunks():
                    destination.write(chunk)

            # Extract text and compute baseline ATS-like scores (keywords/skills/sections/tips)
            resume_text = extract_text(file_path)
            computed = compute_scores(job_description, resume_text)

            # Run model inference on the uploaded resume
            score = infer_resume(model, tokenizer, file_path)
            model_final_score = round(score * 100, 1)

            # Combine model output with computed metrics for display
            computed["final_score"] = model_final_score
            computed["model_score"] = model_final_score

            result = computed

            chart_data = json.dumps([
                result["keyword_score"],
                result["skill_score"],
                result["soft_score"],
                result["section_score"]
            ])

    return render(request, "upload.html", {
        "result": result,
        "chart_data": chart_data,
        "tips": result["tips"] if result else []
    })
def register_page(request):

    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if password1 == password2:
            if not User.objects.filter(username=username).exists():
                User.objects.create_user(
                    username=username,
                    email=email,
                    password=password1
                )
                return redirect('login')

    return render(request, "signup.html")