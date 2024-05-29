#!/bin/sh

init() {
    python manage.py collectstatic --no-input 
    python manage.py init_public_tenant 
    python manage.py init_public_permissions
    python manage.py init_public_games
    python manage.py init_public_shop
    python manage.py ensure_adminuser --username=$SUPERUSER_USERNAME --email=$SUPERUSER_EMAIL --password=$SUPERUSER_PASSWORD 
}

migrate() {
    python manage.py makemigrations
    python manage.py migrate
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


if [ "$INIT_SEREVER" = "True" ]
then
    init
    migrate
elif [ "$MAKE_MIGRATIONS" = "True" ]
then
    migrate
fi

start_server