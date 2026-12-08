FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY *.py ./

# Sin ventanas dentro del contenedor: los gráficos solo se guardan en archivos
ENV MPLBACKEND=Agg

CMD ["python", "main_hito3.py"]