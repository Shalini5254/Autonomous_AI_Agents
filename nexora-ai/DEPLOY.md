# Get a live link (Render)
1. Create an empty GitHub repository.
2. In this folder:

        git init && git add . && git commit -m "NEXORA AI"
        git branch -M main
        git remote add origin https://github.com/YOUR_NAME/nexora-ai.git
        git push -u origin main

3. Sign in at https://render.com, choose New, then Blueprint, and select the repository.
4. Approve. When the build finishes, open the URL shown on the nexora-ai service.

Check Render's current free plan limits first: free services sleep when idle
and free databases expire.
