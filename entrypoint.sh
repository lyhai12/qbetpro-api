#!/bin/sh

python manage.py collectstatic --no-input 
python manage.py init_public_tenant 
python manage.py init_public_permissions 
python manage.py ensure_adminuser --username=$SUPERUSER_USERNAME --email=$SUPERUSER_EMAIL --password=$SUPERUSER_PASSWORD 


if [ "$DEBUG" = "True" ]
then
    echo "Starting development server"
    python manage.py runserver 0.0.0.0:8000
else
    echo "Starting production server"
    gunicorn --config gunicorn.conf.py config.wsgi:application
fi
