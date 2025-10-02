from django.shortcuts import render
from rest_framework.generics import ListCreateAPIView,CreateAPIView, RetrieveDestroyAPIView
from rest_framework.response import Response
from rest_framework import permissions,mixins,status
from rest_framework.exceptions import ValidationError
from .models import Post, Vote
from .serializers import PostSerializer, VoteSerializer


class PostListView(ListCreateAPIView):
    queryset = Post.objects.all() 
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(poster=self.request.user)
        
class PostDetailView(RetrieveDestroyAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]    
    
    def delete(self, request, *args, **kwargs):
        #post variable
        post = Post.objects.filter(pk=kwargs['pk'], poster=self.request.user)
        # with post we check if current post belongs to current user
        if post.exists():
            return self.destroy(request, *args, **kwargs)
        else:
            raise ValidationError("You can't delete this post")
    
    
    
        
class VoteCreateView(CreateAPIView, mixins.DestroyModelMixin):
    serializer_class = VoteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        post = Post.objects.get(pk=self.kwargs['pk'])
        return Vote.objects.filter(voter=user, post=post)
    
    def perform_create(self, serializer):
        if self.get_queryset().exists():
            raise ValidationError("You have already voted for this post")
        serializer.save(voter=self.request.user, post=Post.objects.get(pk=self.kwargs['pk']))   
        
    def delete(self, request, *args, **kwargs):
        if self.get_queryset().exists():
            self.get_queryset().delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        else:
            raise ValidationError("You never voted for this post")
    
    