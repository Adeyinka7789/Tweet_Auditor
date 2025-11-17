from django.urls import path
from .views import start_audit, view_flagged, mark_deleted, delete_on_x

urlpatterns = [
    path('', start_audit, name='start_audit'),
    path('session/<int:session_id>/', view_flagged, name='view_flagged'),
    path('tweet/<int:tweet_id>/delete/', mark_deleted, name='mark_deleted'),
    path('tweet/<int:tweet_id>/delete-on-x/', delete_on_x, name='delete_on_x'),
]