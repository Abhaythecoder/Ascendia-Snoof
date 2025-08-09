from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Project, Issue, Comment
from .forms import ProjectForm, IssueForm, CommentForm
from .forms import UserRegisterForm
from django.contrib.auth import login
from django.views.generic import UpdateView, DeleteView
from django.urls import reverse_lazy
from django.urls import reverse
from django.http import HttpResponseForbidden
import os

# FIX 1: Import the correct helper functions from utils.py
# The `send_email_brevo` import is no longer needed here.
from .utils import send_new_issue_notification


@login_required
def create_project(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.author = request.user
            project.save()
            return redirect('home:project_list')
    else:
        form = ProjectForm()
    return render(request, 'project_form.html', {'form': form})


def project_list(request):
    projects = Project.objects.all()
    return render(request, 'project_list.html', {'projects': projects})


def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    issues = project.issues.all()
    return render(request, 'project_detail.html', {'project': project, 'issues': issues})


@login_required
def create_issue(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == 'POST':
        form = IssueForm(request.POST)
        if form.is_valid():
            issue = form.save(commit=False)
            issue.project = project
            issue.created_by = request.user
            issue.save()

            try:
                issue_url = request.build_absolute_uri(
                    reverse('home:issue_detail', kwargs={'pk': issue.pk})
                )
                if issue.assigned_to:
                    send_assignment_notification(issue, issue.assigned_to, issue_url)
                else:
                    send_new_issue_notification(issue, issue_url)
            except Exception as e:
                print(f"ERROR: Failed to send notification email. Error: {e}")
                messages.warning(request, "Issue was created, but the notification email could not be sent.")
            
            return redirect('home:project_detail', pk=project.pk)
    else:
        form = IssueForm()
    return render(request, 'issue_form.html', {'form': form, 'project': project})


@login_required
def issue_detail(request, pk):
    issue = get_object_or_404(Issue, pk=pk)
    comments = issue.comments.all()

    if request.method == 'POST':
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.issue = issue
            comment.author = request.user
            comment.save()
            return redirect('home:issue_detail', pk=issue.pk)
    else:
        comment_form = CommentForm()

    return render(request, 'issue_detail.html', {
        'issue': issue,
        'comments': comments,
        'comment_form': comment_form,
    })

@require_POST
@login_required
def toggle_issue(request, issue_id):
    issue = get_object_or_404(Issue, id=issue_id)
    issue.is_completed = not issue.is_completed
    issue.save()
    msg = "Marked complete" if issue.is_completed else "Marked incomplete"
    messages.success(request, f"Issue '{issue.title}' {msg}.")
    return redirect('home:issue_detail', pk=issue.id)


@require_POST
@login_required
def delete_issue(request, issue_id):
    issue = get_object_or_404(Issue, id=issue_id)
    title = issue.title
    issue.delete()
    messages.success(request, f"Issue '{title}' deleted.")
    return redirect('home:project_list')


def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Account created for {user.username}!')
            return redirect('home:project_list')
    else:
        form = UserRegisterForm()
    return render(request, 'registration/register.html', {'form': form})

def index_view(request):
    if request.user.is_authenticated:
        return redirect('home:landing')
    else:
        return redirect('home:login')

def landing(request):
    return render(request, 'landing.html')

class ProjectUpdateView(UpdateView):
    model = Project
    fields = ['name', 'description']
    template_name = 'project_form.html'
    success_url = reverse_lazy('home:project_list')

class ProjectDeleteView(DeleteView):
    model = Project
    template_name = 'project_confirm_delete.html'
    success_url = reverse_lazy('home:project_list')


# FIX 2: Update the IssueUpdateView to use the correct function call
class IssueUpdateView(UpdateView):
    model = Issue
    fields = ['title', 'description', 'status', 'assigned_to']
    template_name = 'issue_form.html'

    def form_valid(self, form):
        old_assigned_to = self.get_object().assigned_to
        self.object = form.save()
        new_assigned_to = self.object.assigned_to

        if new_assigned_to and new_assigned_to != old_assigned_to:
            try:
                issue_url = self.request.build_absolute_uri(
                    reverse('home:issue_detail', kwargs={'pk': self.object.pk})
                )
                # The function call now correctly includes the issue_url
                send_assignment_notification(self.object, new_assigned_to, issue_url)
            except Exception as e:
                print(f"ERROR: Failed to send assignment notification on update. Error: {e}")

        return super().form_valid(form)

    def get_success_url(self):
        return reverse('home:issue_detail', kwargs={'pk': self.object.pk})
    

def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    issue_pk = comment.issue.pk

    if request.user != comment.author:
        return HttpResponseForbidden("You are not allowed to delete this comment.")
    
    if request.method == 'POST':
        comment.delete()
        return redirect('home:issue_detail', pk=issue_pk)

    return redirect('home:issue_detail', pk=issue_pk)


def test_email(request):
    # This requires the base send_email_brevo to be imported if you want to use it
    # from .utils import send_email_brevo 
    # For now, I've left it commented out as it's not used elsewhere.
    pass