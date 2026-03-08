import csv
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.db.models import Sum
from .models import Expense
from .forms import ExpenseForm
from datetime import datetime, timedelta
from django.utils import timezone

def expense_list(request):
    expenses = Expense.objects.all().order_by('-date')
    
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if start_date:
        expenses = expenses.filter(date__gte=start_date)
    if end_date:
        expenses = expenses.filter(date__lte=end_date)
        
    total = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Calculate daily/weekly totals
    today = timezone.localdate()
    start_of_week = today - timedelta(days=today.weekday())
    
    daily_total = Expense.objects.filter(date=today).aggregate(Sum('amount'))['amount__sum'] or 0
    weekly_total = Expense.objects.filter(date__gte=start_of_week).aggregate(Sum('amount'))['amount__sum'] or 0

    context = {
        'expenses': expenses,
        'total': total,
        'start_date': start_date,
        'end_date': end_date,
        'daily_total': daily_total,
        'weekly_total': weekly_total,
    }
    return render(request, 'expenses/expense_list.html', context)

def add_expense(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('expense_list')
    else:
        # Default to today's date for new expenses
        form = ExpenseForm(initial={'date': timezone.localdate()})
    
    return render(request, 'expenses/add_expense.html', {'form': form})

def delete_expense(request, pk):
    if request.method == 'POST':
        expense = Expense.objects.get(pk=pk)
        expense.delete()
    return redirect('expense_list')

def export_expenses(request):
    expenses = Expense.objects.all().order_by('-date')
    
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if start_date:
        expenses = expenses.filter(date__gte=start_date)
    if end_date:
        expenses = expenses.filter(date__lte=end_date)
        
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="expenses.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Title', 'Person Name', 'Amount', 'Date'])
    
    for expense in expenses:
        writer.writerow([expense.title, expense.person_name, expense.amount, expense.date])
        
    return response
