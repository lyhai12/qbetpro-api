# Qbetpro API

- Before running the container make sure you rename `.env-template` to `.env` and supply all the required environment variables there.
- To start the API server you'll need docker and docker-compose installed. Then simply run this commands respectively `docker-compose build` and then `docker-compose up`.
- After running the docker container you'll be able to interact with the API on port 8000.


# Production
- For redis overcommit_memory issue, it must be solved directly on the docker host, by adding vm.overcommit_memory = 1 in the /etc/sysctl.conf.
- logs can be found in `/var/log`.
