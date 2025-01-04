from django.urls import path
from . import views
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('register/',views.register, name='register'),
    path('login/',views.login_view, name='login'),
    path('dashboard/',views.dashboard, name='dashboard'),
    path('call/',views.call, name='call'),
     path('join/',views.join_room, name='join_room'),
    path('meeting/',views.videocall, name='meeting'),
    path('logout/',views.logout_view, name='logout'),
    path('direct/',views.direct, name='direct'),
    path('detect/',views.detect_drowsiness, name='detect_drowsiness'),
   path('upload/',views.upload, name='upload'),
   path('detect_video/',views.detect_video, name='detect_video'),
   path('external/',views.external, name='external'),
    path('extern/',views.extern, name='extern'),
    path('web/',views.web, name='web'),
   
    path('',views.index, name='index'),

]   
