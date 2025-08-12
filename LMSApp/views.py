from pyexpat.errors import messages
from django.shortcuts import  get_object_or_404, redirect, render
from LMSApp.models import *
from LMSApp.models import Member
from datetime import datetime
from django.views.decorators.http import require_POST
from django.core.mail import send_mail
from django.conf import settings
from django.core.paginator import Paginator

# Create your views here.
def homePage(request):
    books = Book.objects.all()
    memberinfo = Member.objects.all()
    overdue_books = Member.objects.filter(dueDate__lt=date.today())
    
    # Pagination for books
    book_paginator = Paginator(books, 5)  # Show 10 books per page
    book_page_number = request.GET.get('book_page')
    book_page_obj = book_paginator.get_page(book_page_number)
    
    # Pagination for overdue books
    overdue_paginator = Paginator(overdue_books, 10)  # Show 10 overdue items per page
    overdue_page_number = request.GET.get('overdue_page')
    overdue_page_obj = overdue_paginator.get_page(overdue_page_number)
    
    context = {
        'books': book_page_obj,
        'memberinfo': memberinfo,
        'overdue_books': overdue_page_obj
    }
    return render(request, 'LMS1.html', context)


    
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from datetime import datetime
from .models import Book, Member

def issue_book(request, book_id=None):
    # Initialize context
    context = {
        'default_due_date': datetime.now().date()
    }

    if book_id:
        book = get_object_or_404(Book, id=book_id)
        context['data'] = book

    if request.method == 'POST':
        data = request.POST
        member_name = data.get('member_name')
        member_email = data.get('member_email')
        member_rollNo = data.get('member_rollNo')
        dueDate = data.get('dueDate')
        book_id = data.get('book_id')
        
        if not all([member_name, member_email, member_rollNo, dueDate, book_id]):
            messages.error(request, 'Please fill all the required fields!')
            return render(request, 'issue_book.html', context)
        
        try:
            book = Book.objects.get(id=book_id)
            if book.available_books <= 0:
                messages.error(request, 'No copies of this book available!')
                return render(request, 'issue_book.html', context)
            
            # Create member record with issued book
            Member.objects.create(
                member_name=member_name,
                member_email=member_email,
                member_rollNo=member_rollNo,
                dueDate=dueDate,
                issued_book=book,
                issued_date=date.today()  # Add issued date
            )
            # Decrement available books
            book.available_books -= 1
            book.save()
            messages.success(request, 'Book issued successfully!')
            return redirect('homePage')
            
        except Book.DoesNotExist:
            messages.error(request, 'Selected book does not exist!')
        except Exception as e:
            messages.error(request, f"An error occurred: {str(e)}")

    return render(request, 'issue_book.html', context)

@require_POST
def return_book(request, member_id):
    member = get_object_or_404(Member, id=member_id)
    book = member.issued_book
    
    try:
        # Increase available books count
        book.available_books += 1
        book.save()
        
        # Delete the member record
        member.delete()
        
        messages.success(request, f'Book "{book.title}" has been returned successfully!')
    except Exception as e:
        messages.error(request, f'Error returning book: {str(e)}')
    
    return redirect('homePage')

