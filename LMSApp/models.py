from datetime import date
from django.db import models
from django.utils import timezone

# Create your models here.
class Book(models.Model):
    GENRE_CHOICES = [
        ('Fiction', 'Fiction'),
        ('Dystopian', 'Dystopian'),
        ('Classic', 'Classic'),
        ('Romance', 'Romance'),
        ('Fantasy', 'Fantasy'),
        ('Adventure', 'Adventure'),
        ('Literature', 'Literature'),
    ]
    
    cover = models.ImageField(upload_to='book_covers/', blank=True, null=True)
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    genre = models.CharField(max_length=50, choices=GENRE_CHOICES)
    available_books = models.IntegerField(null= False)
    # published_date = models.DateField(blank=True, null=True)
    # isbn = models.CharField(max_length=1000, blank=True, null=True)
    
    def __str__(self):
        return self.title
    

class Member(models.Model):
    member_name = models.CharField(max_length=100, null=False, blank=False)
    member_email = models.EmailField(max_length=100, null=False, blank=False)
    member_rollNo = models.CharField(max_length=10, null=False, blank=False)
    dueDate = models.DateField(null=False, blank=False)
    issued_book = models.ForeignKey(Book, on_delete=models.CASCADE, null=True)
    issued_date = models.DateField(default=timezone.now)  # Add this field to track when book was issued
    
    def __str__(self):
        return self.member_name
    
    @property
    def is_overdue(self):
        return date.today() > self.dueDate
    
    @property
    def days_overdue(self):
        if self.is_overdue:
            return (date.today() - self.dueDate).days
        return 0
    
    @property
    def calculate_fine(self):
        # Example: $1 per day after due date
        fine_rate = 1  # dollars per day
        return self.days_overdue * fine_rate

    
