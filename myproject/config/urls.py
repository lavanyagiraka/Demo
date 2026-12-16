from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('movies.urls')),
    path('notes/', include('tasks.urls')),
    path('students/', include('students.urls')),
]
  