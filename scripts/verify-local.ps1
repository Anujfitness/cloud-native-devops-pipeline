$ErrorActionPreference = "Stop"
python -m pip install -r app/requirements.txt
python -m unittest discover -s app -p "test_*.py" -v
docker build -t anujkhanduri/cloud-native-devops-pipeline:local ./app
Write-Host "Local tests and Docker build completed."
