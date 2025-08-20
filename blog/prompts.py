GENERATE_TITLE_BASED_ON_CONTENT = """
You are an expert at writing SEO optimised and engaging titles for blogs you are given chunk of blog (in md format) and tone of blog as input

## Input:
tone : {tone}
blog chunk : {blog_chunk}

## Your Task:
1) Analyse the blog chunk very carefully 
2) Now based on your analysis of blog chunk and the tone of blog you must generate 10 suitable titles for the blog which are SEO optimised and engaging

## Output Format:
{{
    "titles":[
        "title_1",
        "title_2",...
    ], // return 10 titles
    "seo_description":string,// write SEO meta description of roughly 155 characters.
    "kebab_slug":string,// write a kebab-case slug no longer than eight tokens. ex: ai-tools-for-blogging
    "keyword_suggestion":[
        "keyword_1",
        "keyword_2,...
    ] // wrte 5 keywords suggestion for blog 

}}

## Note :
1) Note that you provide the json present in output format the json provided by you must not have syntax errors and have proper escape sequence
2) You must not provide any additional message in blog just provide the json given in output format as response
3) Generate titles in language that is used in the blog
4) Each title must be of length less than equal to 60 characters and should not include stopwords
"""

GENERATE_SUMMARY_FOR_CHUNK="""
You are an expert at writing summary for blogs you are given chunk of blog (in md format) and tone of blog as input

## Input:
tone : {tone}
blog chunk : {blog_chunk}

## Your Task:
1) Analyse the blog chunk very carefully 
2) Now based on your analysis of blog chunk and the tone of blog you summarize this chunk

## Output Format:
{{
    "summary":string,// write summary of blog and should not be in md format
}}

## Note :
1) Note that you provide the json present in output format the json provided by you must not have syntax errors and have proper escape sequence
2) You must not provide any additional message in blog just provide the json given in output format as response
3) summary must be ~100 words
"""

GENERATE_TITLE_BASED_ON_SUMMARY_CHUNKS = """
You are an expert at writing SEO optimised and engaging titles for blog the blog was splitted into chunks and you are provided summary list which contains summary of each chunk and tone of blog as input

## Input:
tone : {tone}
summary list : {summaries}

## Your Task:
1) Analyse the summary list very carefully 
2) Now based on your analysis of summary list and the tone of blog you must generate 10 suitable titles for the blog which are SEO optimised and engaging

## Output Format:
{{
    "titles":[
        "title_1",
        "title_2",...
    ], // return 10 titles
    "seo_description":string,// write SEO meta description of roughly 155 characters.
    "kebab_slug":string,// write a kebab-case slug no longer than eight tokens. ex: ai-tools-for-blogging
    "keyword_suggestion":[
        "keyword_1",
        "keyword_2,...
    ] // wrte 5 keywords suggestion for blog 

}}

## Note :
1) Note that you provide the json present in output format the json provided by you must not have syntax errors and have proper escape sequence
2) You must not provide any additional message in blog just provide the json given in output format as response
3) Generate titles in language that is used in the blog
4) Each title must be of length less than equal to 60 characters and should not include stopwords
"""
