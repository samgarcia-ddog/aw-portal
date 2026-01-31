# Activa el entorno virtual
cd C:\apps\aw-portal
.\.venv\Scripts\Activate

# Carga variables del entorno (desde .env)
pip install python-dotenv | Out-Null
python -c "from dotenv import load_dotenv; load_dotenv(); import os; print('Service:', os.getenv('OTEL_SERVICE_NAME'))"

# Inicia app instrumentada
opentelemetry-instrument --service_name "aw-portal" python app.py
