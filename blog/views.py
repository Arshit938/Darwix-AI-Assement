from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from blog.agents import agent_1,agent_2
from rest_framework.permissions import IsAuthenticated

# Create your views here.

class GenerateOptimisedTitles(APIView):
    permission_classes = [IsAuthenticated]
    def post(self,request):
        try:
            blog = request.data.get("body_markdown",None)
            if not blog:
                return Response(
                    {
                        "message":"body_markdown is required field in it fill blog in md format",
                        "status":"warning"
                    },status=status.HTTP_400_BAD_REQUEST
                )
            deepthink = request.data.get("deepthink",False)
            tone = request.data.get("tone",None)
            if not tone:
                return Response(
                    {
                        "message":"tone is required field in it fill the tone of title you want like formal, casual or clickbait",
                        "status":"warning"
                    },status=status.HTTP_400_BAD_REQUEST
                )
            if not deepthink:
                resp = agent_1(blog=blog,tone=tone)
            else:
                resp = agent_2(blog=blog,tone=tone)
                
            return Response(
                {
                    "message":"Titles generated successfully!",
                    "status":"success",
                    "titles":resp.get("titles"),
                    "seo_description" : resp.get("seo_description"),
                    "kebab_slug" : resp.get("kebab_slug"),
                    "keyword_suggestion" : resp.get("keyword_suggestion")
                },status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                {
                    "message":f"Error -> {e}",
                    "status":"error"
                },status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )