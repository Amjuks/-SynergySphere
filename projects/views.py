import json

from collections import OrderedDict
from datetime import date

from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from .models import Project, Membership, Task
from .forms import TaskForm, CommentForm
from .utils import notify

@login_required
def dashboard(request):
    memberships = Membership.objects.filter(user=request.user)
    projects = [m.project for m in memberships]
    return render(request, "projects/dashboard.html", {"projects": projects})

@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)

    members = project.memberships.select_related("user").all()

    # Filter tasks by project + status explicitly
    tasks_todo = Task.objects.filter(project=project, status="todo")
    tasks_in_progress = Task.objects.filter(project=project, status="in_progress")
    tasks_done = Task.objects.filter(project=project, status="done")

    progress = project.get_progress() if hasattr(project, "get_progress") else 0
    form = CommentForm()
    today = date.today()

    return render(
        request,
        "projects/project_detail.html",
        {
            "project": project,
            "members": members,
            "tasks_todo": tasks_todo,
            "tasks_in_progress": tasks_in_progress,
            "tasks_done": tasks_done,
            "progress": progress,
            "form": form,
            "today": today,
        },
    )

@login_required
def create_project(request):
    if request.method == "POST":
        name = request.POST.get("name")
        desc = request.POST.get("description")
        if name:
            project = Project.objects.create(name=name, description=desc, created_by=request.user)
            Membership.objects.create(user=request.user, project=project, role="owner")
            return redirect("project_detail", pk=project.pk)
    return render(request, "projects/create_project.html")

@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk)
    return render(request, "projects/task_detail.html", {"task": task})

@login_required
def create_task(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)
    if request.method == "POST":
        form = TaskForm(request.POST)
        print(form.errors)
        if form.is_valid():
            task = form.save(commit=False)
            task.project = project     
            task.save()
            if task.assignee:
                notify(task.assignee, f"You've been assigned to task: {task.title}")
            return redirect("project_detail", pk=project.pk) 
    else:
        form = TaskForm()
    return render(request, "projects/create_task.html", {"form": form, "project": project})

@login_required
def edit_task(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            if task.assignee:
                notify(task.assignee, f"You've been assigned to task: {task.title}")
            return redirect("task_detail", pk=task.pk)
    else:
        form = TaskForm(instance=task)
    return render(request, "projects/edit_task.html", {"form": form, "task": task})

@login_required
def mark_task_done(request, pk):
    task = get_object_or_404(Task, pk=pk)
    task.status = "done"
    task.save()
    return redirect("project_detail", pk=task.project.pk) 

@login_required
def delete_task(request, pk):
    task = get_object_or_404(Task, pk=pk)
    project_pk = task.project.pk
    task.delete()
    messages.success(request, "Task deleted successfully!")  # optional feedback
    return redirect("project_detail", pk=project_pk)

@login_required
def add_comment(request, project_pk, task_pk=None):
    project = get_object_or_404(Project, pk=project_pk)
    task = get_object_or_404(Task, pk=task_pk) if task_pk else None

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.project = project
            comment.task = task
            comment.author = request.user
            comment.save()
            return redirect("project_detail", pk=project.pk)
    else:
        form = CommentForm()
    return render(request, "projects/add_comment.html", {"form": form, "project": project, "task": task})

@login_required
def mark_notifications_read(request):
    request.user.notifications.update(read=True)
    return redirect(request.META.get('HTTP_REFERER', '/'))

@login_required
def open_notifications(request):
    request.user.notifications.update(read=True)
    return redirect(request.META.get('HTTP_REFERER', '/'))

@csrf_exempt
@login_required
def update_task_status(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            task_id = data.get("task_id")
            new_status = data.get("status")

            if new_status not in dict(Task.STATUS_CHOICES):
                return JsonResponse({"success": False, "error": "Invalid status"}, status=400)

            task = Task.objects.get(pk=task_id)

            # Optional: validate access
            if not Membership.objects.filter(user=request.user, project=task.project).exists():
                return JsonResponse({"success": False, "error": "Permission denied"}, status=403)

            task.status = new_status
            task.save()
            return JsonResponse({"success": True})
        except Task.DoesNotExist:
            return JsonResponse({"success": False, "error": "Task not found"}, status=404)
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    return JsonResponse({"success": False, "error": "Invalid method"}, status=405)