from django.shortcuts import render, redirect, get_object_or_404
from .models import Employee
from .forms import EmployeeForm
from .models import Department
from django.db.models import Count
from .forms import DepartmentForm
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout

def home(request):
    total_employees = Employee.objects.count()
    total_departments = Department.objects.count()

    # Get employee count per department
    dept_data = Employee.objects.values('department__name').annotate(count=Count('id'))
    labels = [d['department__name'] for d in dept_data]
    data = [int(d['count']) for d in dept_data]


    context = {
        'total_employees': total_employees,
        'total_departments': total_departments,
        'labels': labels,
        'data': data,
    }
    return render(request, 'records/home.html', context)

def employee_list(request):
    employees = Employee.objects.all()
    return render(request, 'records/employee_list.html', {'employees': employees})

def add_employee(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('employee_list')
    else:
        form = EmployeeForm()
    return render(request, 'records/add_employee.html', {'form': form})

def update_employee(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    form = EmployeeForm(request.POST or None, instance=employee)
    if form.is_valid():
        form.save()
        return redirect('employee_list')
    return render(request, 'records/update_employee.html', {'form': form})

def delete_employee(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    employee.delete()
    return redirect('employee_list')

from .models import Department  # assuming you have a Department model

def department_list(request):
    departments = Department.objects.all()  # get all departments
    return render(request, 'records/department_list.html', {'departments': departments})

def department_create(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('department_list')
    else:
        form = DepartmentForm()
    return render(request, 'records/department_form.html', {'form': form})

# Update
def department_update(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            return redirect('department_list')
    else:
        form = DepartmentForm(instance=department)
    return render(request, 'records/department_form.html', {'form': form})

# Delete
def department_delete(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        department.delete()
        return redirect('department_list')
    return render(request, 'records/department_confirm_delete.html', {'department': department})

def employee_detail(request, pk):
    employee = get_object_or_404(Employee, id=pk)
    return render(request, 'records/employee_detail.html', {'employee': employee})

def signup(request):
    if request.method == "POST":
        firstname = request.POST['fname']
        lastname = request.POST['lname']
        username = request.POST['uname']
        em = request.POST['email']
        p1 = request.POST['psw']
        p2 = request.POST['psw1']

        if p1 == p2:
            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
            elif User.objects.filter(email=em).exists():
                messages.error(request, "Email already in use.")
            else:
                User.objects.create_user(
                    username=username,
                    email=em,
                    password=p1,
                    first_name=firstname,
                    last_name=lastname
                )
                messages.success(request, "Signup successful. Please log in.")
                return redirect('login')
        else:
            messages.error(request, "Passwords do not match.")
        return render(request, "records/signup.html")

    return render(request, "records/signup.html")

def user_login(request):
    if request.method == 'POST':
        uname = request.POST.get('uname')
        psw = request.POST.get('psw')
        user = authenticate(request, username=uname, password=psw)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Invalid username or password.")
            return render(request, 'records/login.html')

    return render(request, 'records/login.html')


def user_logout(request):
    logout(request)
    return redirect('/')