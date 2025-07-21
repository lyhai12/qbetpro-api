#!/bin/sh
cd api

migrate() {
    python manage.py makemigrations
    python manage.py migrate
}

init() {
    python manage.py collectstatic --no-input 
    python manage.py init_public_tenant 
    python manage.py init_public_permissions
    python manage.py init_public_games 
    python manage.py ensure_adminuser --username=$SUPERUSER_USERNAME --email=$SUPERUSER_EMAIL --password=$SUPERUSER_PASSWORD 
}

start_server() {
    if [ "$DEBUG" = "True" ]
    then
        echo "Starting development server"
        python manage.py runserver 0.0.0.0:8000
    else
        echo "Starting production server"
        gunicorn --config gunicorn.conf.py config.wsgi:application
    fi
}


if [ "$MAKE_MIGRATIONS" = "True" ]
then
    migrate
fi

if [ "$INIT_SEREVER" = "True" ]
then
    init
fi

start_server