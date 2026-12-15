http://127.0.0.1:8000

python -m uvicorn main:app --reload


Blog Post Guide-

Use two terminals:
- Local PowerShell to convert and transfer the files.
- Hostinger SSH terminal to run WP-CLI on the WordPress site.
These steps create the post as a draft first, so you can review it before publishing.
1. Convert the Markdown article to HTML locally
In local PowerShell:
cd C:\python_jwt_postgres
python -m pip install Markdown
Create convert_blog.py in that folder with:
from pathlib import Path
import re
import markdown

source = Path("blog_post.md").read_text(encoding="utf-8")
body = re.sub(r"\A---\s*\r?\n.*?\r?\n---\s*\r?\n", "", source, count=1, flags=re.S)
html = markdown.markdown(body, extensions=["extra"])
html = html.replace(
    "downloads/jwtvalidationblogpost.pdf",
    "https://themediagen.org/wp-content/uploads/jwtvalidationblogpost.pdf",
)
Path("blog_post.html").write_text(html, encoding="utf-8")
Then run:
python .\convert_blog.py
The extra extension handles Markdown tables and fenced code blocks. Python-Markdown documentation
2. Upload the article and PDF
Keep your existing SSH window open. Open a second, local PowerShell window. Use the SSH host, username, and port from Hostinger’s SSH details; replace the placeholders below:
scp -P <PORT> C:\python_jwt_postgres\blog_post.html <SSH_USER>@<SSH_HOST>:~/domains/themediagen.org/public_html/blog_post.html
scp -P <PORT> C:\python_jwt_postgres\downloads\jwtvalidationblogpost.pdf <SSH_USER>@<SSH_HOST>:~/domains/themediagen.org/public_html/wp-content/uploads/jwtvalidationblogpost.pdf
For example, <SSH_USER> is the username you see in your SSH prompt. Use the actual SSH host and port shown in Hostinger.
3. Create the draft in WordPress
In the SSH terminal, go to the WordPress directory:
cd ~/domains/themediagen.org/public_html
Check whether a post with that slug already exists:
wp post list --name=jwt-token-validation-fastapi-postgresql-ai-rag --fields=ID,post_title,post_status --format=table
If it returns no matching post, create the draft:
wp post create ./blog_post.html \
  --post_type=post \
  --post_title="Building and Testing JWT Token Validation for FastAPI, PostgreSQL, and AI/RAG Backends" \
  --post_name=jwt-token-validation-fastapi-postgresql-ai-rag \
  --post_excerpt="Build a local FastAPI and PostgreSQL authentication flow with Argon2 password hashing, PyJWT HS256 tokens, active-user checks, and practical protections for LLM and RAG APIs." \
  --tags_input="FastAPI,JWT,PostgreSQL,LLM,RAG,Python" \
  --post_status=draft \
  --porcelain
WP-CLI can create a post from a content file and set its title, excerpt, tags, slug, and status. WP-CLI post create documentation

Copy the numeric ID it prints, then find the draft in WordPress Admin → Posts → All Posts, review it, and publish it there. Or publish from SSH with:
wp post update <POST_ID> --post_status=publish
The PDF link in the article will point to https://themediagen.org/wp-content/uploads/jwtvalidationblogpost.pdf. After publishing, open the post and test that link. If you see a “file not found” error, verify the PDF transfer and the wp-content/uploads path.



wp user update 1 --display_name="Surya" --user_nicename="Surya"
wp post update 1550 --post_author=1





cd ~/domains/themediagen.org/public_html 2>/dev/null || cd ~/public_html
ROADMAP_ID=$(wp post list --post_type=post --name="python-learning-roadmap-for-nodejs-developers" --field=ID) && wp media import Python_Roadmap_Node.js_Developers.png --post_id="$ROADMAP_ID" --title="Python Learning Roadmap for Node.js Developers" --alt="Python Learning Roadmap for Node.js Developers" --featured_image && wp litespeed-purge all 2>/dev/null && rm -f Python_Roadmap_Node.js_Developers.png && echo "Featured image set for post $ROADMAP_ID"




scp -P 65002 C:\Users\SAMSUNG\Downloads\tmg_resume_builder.php u962675152@145.223.77.137:~/domains/themediagen.org/public_html/wp-content/themes/themediagen-academy-child/tmg_resume_builder.php


scp -P 65002 C:\Users\SAMSUNG\Downloads\tmg_resume_builder.php u962675152@145.223.77.137:~/domains/themediagen.org/public_html/wp-content/themes/themediagen-academy-child/tmg_resume_builder.php


















cat >> wp-content/themes/themediagen-academy-child/style.css <<'CSS'

/* Resume Builder: maximize vertical height of preview panel */
@media (min-width: 901px) {

    body.page-id-1561 .tmg-rb-preview-col {
        height: 100vh !important;
        min-height: 159vh !important;
        max-height: none !important;
        overflow-y: auto !important;
        overflow-x: hidden !important;
        position: sticky !important;
        top: 80px !important;
        align-self: start !important;
        box-sizing: border-box;
    }

    body.page-id-1561 .tmg-rb-preview-col #tmg-resume-paper {
        min-height: 95vh !important;
        margin-top: 0 !important;
        box-sizing: border-box;
    }
}

@media (max-width: 900px) {
    body.page-id-1561 .tmg-rb-preview-col {
        height: auto !important;
        min-height: 0 !important;
        max-height: none !important;
        position: static !important;
        overflow: visible !important;
    }
}

CSS

wp cache flush
wp litespeed-purge all


cd ~/domains/themediagen.org/public_html

echo "===== BLOG POST ====="

wp post list \
  --post_type=post \
  --name=jwt-token-validation-fastapi-postgresql-ai-rag \
  --fields=ID,post_title,post_status \
  --format=table

echo "===== COVER IMAGE ====="

wp post list \
  --post_type=attachment \
  --s=JWT_AI_RAG \
  --fields=ID,post_title,guid \
  --format=table