import csv
import json
from datetime import date, timedelta

from django.db.models import Sum, Count
from django.http import HttpResponse
from django.views import View
from django.views.generic import (
    TemplateView, CreateView, ListView, DetailView, DeleteView, UpdateView,
)
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy

from .forms import RecordRegisterForm, GoalForm
from .models import LearningRecord, StudyGoal


class IndexView(LoginRequiredMixin, TemplateView):
    template_name = "study_management/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        today = date.today()

        user_records = LearningRecord.objects.filter(user=user)

        # --- Statistics ---
        total_stats = user_records.aggregate(
            total_hours=Sum('duration'),
            total_count=Count('id'),
        )
        context['total_hours'] = round(total_stats['total_hours'] or 0, 1)
        context['total_count'] = total_stats['total_count'] or 0

        days_since_monday = today.weekday()
        week_start = today - timedelta(days=days_since_monday)
        week_hours = user_records.filter(
            date__gte=week_start, date__lte=today
        ).aggregate(h=Sum('duration'))['h'] or 0
        context['week_hours'] = round(week_hours, 1)

        # --- Streak ---
        study_dates = set(
            user_records.values_list('date', flat=True)
        )
        streak = 0
        check_date = today
        while check_date in study_dates:
            streak += 1
            check_date -= timedelta(days=1)
        context['streak'] = streak

        # --- Heatmap ---
        current_week_monday = today - timedelta(days=days_since_monday)
        NUM_WEEKS = 26
        start_date = current_week_monday - timedelta(weeks=NUM_WEEKS - 1)

        records_qs = (
            user_records
            .filter(date__gte=start_date, date__lte=today)
            .values('date')
            .annotate(total_hours=Sum('duration'))
        )
        hours_by_date = {r['date']: r['total_hours'] or 0 for r in records_qs}

        weeks = []
        month_labels = []
        prev_month = None

        for week_idx in range(NUM_WEEKS):
            week_monday = start_date + timedelta(weeks=week_idx)
            week_data = []
            for day_offset in range(7):
                cell_date = week_monday + timedelta(days=day_offset)
                hours = hours_by_date.get(cell_date, 0)

                if hours == 0:
                    level = 0
                elif hours < 1:
                    level = 1
                elif hours < 2:
                    level = 2
                elif hours < 4:
                    level = 3
                else:
                    level = 4

                is_future = cell_date > today
                week_data.append({
                    'date_str': cell_date.strftime('%Y-%m-%d'),
                    'hours': round(hours, 1),
                    'level': level,
                    'is_future': is_future,
                })

                if day_offset == 0:
                    current_month = cell_date.month
                    if prev_month is None or current_month != prev_month:
                        month_labels.append({
                            'week_index': week_idx,
                            'label': f'{cell_date.month}月',
                        })
                        prev_month = current_month

            weeks.append(week_data)

        heatmap_rows = []
        for day_idx in range(7):
            row = [week[day_idx] for week in weeks]
            heatmap_rows.append(row)

        context['heatmap_rows'] = heatmap_rows
        context['heatmap_month_labels'] = month_labels
        context['heatmap_num_weeks'] = NUM_WEEKS

        # --- Category Chart ---
        category_data = (
            user_records
            .values('category')
            .annotate(total=Sum('duration'))
            .order_by('-total')
        )
        context['category_chart_labels'] = json.dumps(
            [c['category'] for c in category_data]
        )
        context['category_chart_data'] = json.dumps(
            [round(c['total'], 1) for c in category_data]
        )

        # --- Current Month Goal ---
        current_goal = StudyGoal.objects.filter(
            user=user, year=today.year, month=today.month
        ).first()
        if current_goal:
            month_hours = user_records.filter(
                date__year=today.year, date__month=today.month
            ).aggregate(h=Sum('duration'))['h'] or 0
            context['current_goal'] = current_goal
            context['goal_current_hours'] = round(month_hours, 1)
            context['goal_progress'] = min(
                round(month_hours / current_goal.target_hours * 100, 1)
                if current_goal.target_hours > 0 else 0,
                100,
            )

        return context


class RecordRegisterView(LoginRequiredMixin, CreateView):
    template_name = "study_management/record_register.html"
    form_class = RecordRegisterForm
    success_url = reverse_lazy('study_management:list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_initial(self):
        initial = super().get_initial()
        if 'duration' in self.request.GET:
            initial['duration'] = self.request.GET['duration']
        if 'date' in self.request.GET:
            initial['date'] = self.request.GET['date']
        return initial

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class RecordUpdateView(LoginRequiredMixin, UpdateView):
    template_name = "study_management/record_edit.html"
    form_class = RecordRegisterForm
    model = LearningRecord
    success_url = reverse_lazy('study_management:list')

    def get_queryset(self):
        return LearningRecord.objects.filter(user=self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs


class RecordListView(LoginRequiredMixin, ListView):
    template_name = "study_management/record_list.html"
    model = LearningRecord

    def get_queryset(self):
        qs = LearningRecord.objects.filter(user=self.request.user)
        category = self.request.GET.get('category')
        if category:
            qs = qs.filter(category=category)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        categories = (
            LearningRecord.objects
            .filter(user=self.request.user)
            .values_list('category', flat=True)
            .distinct()
            .order_by('category')
        )
        context['categories'] = categories
        context['current_category'] = self.request.GET.get('category', '')
        return context


class RecordDetailView(LoginRequiredMixin, DetailView):
    template_name = "study_management/record_detail.html"
    model = LearningRecord

    def get_queryset(self):
        return LearningRecord.objects.filter(user=self.request.user)


class RecordDeleteView(LoginRequiredMixin, DeleteView):
    template_name = "study_management/record_delete.html"
    model = LearningRecord
    success_url = reverse_lazy("study_management:list")

    def get_queryset(self):
        return LearningRecord.objects.filter(user=self.request.user)


class RecordExportCSVView(LoginRequiredMixin, View):
    def get(self, request):
        records = LearningRecord.objects.filter(user=request.user).order_by('-date')
        response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
        response['Content-Disposition'] = 'attachment; filename="learning_records.csv"'
        writer = csv.writer(response)
        writer.writerow(['日付', 'タイトル', '学習内容', 'カテゴリ', '学習時間(h)', 'メモ', 'タグ'])
        for r in records:
            tags = ', '.join(r.tags.values_list('name', flat=True))
            writer.writerow([r.date, r.title, r.content, r.category, r.duration, r.memo, tags])
        return response


class GoalListView(LoginRequiredMixin, ListView):
    template_name = "study_management/goal_list.html"
    model = StudyGoal

    def get_queryset(self):
        return StudyGoal.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        goals_with_progress = []
        for goal in context['object_list']:
            actual = LearningRecord.objects.filter(
                user=self.request.user,
                date__year=goal.year,
                date__month=goal.month,
            ).aggregate(h=Sum('duration'))['h'] or 0
            progress = min(
                round(actual / goal.target_hours * 100, 1) if goal.target_hours > 0 else 0,
                100,
            )
            goals_with_progress.append({
                'goal': goal,
                'actual_hours': round(actual, 1),
                'progress': progress,
            })
        context['goals_with_progress'] = goals_with_progress
        return context


class GoalCreateView(LoginRequiredMixin, CreateView):
    template_name = "study_management/goal_create.html"
    form_class = GoalForm
    success_url = reverse_lazy('study_management:goal_list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class GoalDeleteView(LoginRequiredMixin, DeleteView):
    template_name = "study_management/goal_delete.html"
    model = StudyGoal
    success_url = reverse_lazy('study_management:goal_list')

    def get_queryset(self):
        return StudyGoal.objects.filter(user=self.request.user)


class TimerView(LoginRequiredMixin, TemplateView):
    template_name = "study_management/timer.html"


class ReportView(LoginRequiredMixin, TemplateView):
    template_name = "study_management/report.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        today = date.today()

        # Weekly data (past 12 weeks)
        weekly_labels = []
        weekly_data = []
        for i in range(11, -1, -1):
            week_start = today - timedelta(days=today.weekday()) - timedelta(weeks=i)
            week_end = week_start + timedelta(days=6)
            hours = LearningRecord.objects.filter(
                user=user, date__gte=week_start, date__lte=week_end
            ).aggregate(h=Sum('duration'))['h'] or 0
            weekly_labels.append(week_start.strftime('%-m/%-d'))
            weekly_data.append(round(hours, 1))

        context['weekly_labels'] = json.dumps(weekly_labels)
        context['weekly_data'] = json.dumps(weekly_data)

        # Monthly data (past 12 months)
        monthly_labels = []
        monthly_data = []
        for i in range(11, -1, -1):
            m = today.month - i
            y = today.year
            while m <= 0:
                m += 12
                y -= 1
            hours = LearningRecord.objects.filter(
                user=user, date__year=y, date__month=m
            ).aggregate(h=Sum('duration'))['h'] or 0
            monthly_labels.append(f'{m}月')
            monthly_data.append(round(hours, 1))

        context['monthly_labels'] = json.dumps(monthly_labels)
        context['monthly_data'] = json.dumps(monthly_data)

        return context
