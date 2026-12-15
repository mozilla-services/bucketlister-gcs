FROM python:3.13-slim
ADD *.py /bucketlister/
ADD templates/listing.html /bucketlister/templates/
ADD requirements.txt /bucketlister/
WORKDIR /bucketlister
RUN pip install -r requirements.txt
EXPOSE 8000
CMD ["gunicorn", "-b", "0.0.0.0:8000", "-w", "4", "-k", "gthread", "--threads", "4", "main:app"]
