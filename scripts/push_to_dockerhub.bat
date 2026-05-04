@echo off
echo ========================================
echo  GreenGaurd Ai - Push to Docker Hub
echo  Username: ashwath31
echo ========================================
echo.
echo [1/4] Docker login...
echo (Make sure you have logged in using 'docker login')
echo.
echo [2/4] Building images...
docker compose build
echo.
echo [3/4] Tagging...
docker tag ashwath31/greengaurd-ai-backend:v1.0 ashwath31/greengaurd-ai-backend:latest
docker tag ashwath31/greengaurd-ai-frontend:v1.0 ashwath31/greengaurd-ai-frontend:latest
echo.
echo [4/4] Pushing to Docker Hub...
docker push ashwath31/greengaurd-ai-backend:v1.0
docker push ashwath31/greengaurd-ai-backend:latest
docker push ashwath31/greengaurd-ai-frontend:v1.0
docker push ashwath31/greengaurd-ai-frontend:latest
echo.
echo Saving .tar export...
docker save ashwath31/greengaurd-ai-backend:v1.0 ashwath31/greengaurd-ai-frontend:v1.0 -o greengaurd_ai_v1.tar
echo.
echo ========================================
echo  DONE!  hub.docker.com/u/ashwath31
echo  TAR:   greengaurd_ai_v1.tar
echo  (compress to .rar with WinRAR)
echo ========================================
pause
