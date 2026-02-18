IMAGE_NAME=local/perl-qr
CONTAINER_NAME=perl-qr
PORT=5066

all:

build:	Dockerfile ServerName.conf index.html qr.cgi
	docker build --rm --tag=$(IMAGE_NAME) .

rebuild: build rm run
	@echo -n

run:
	docker run --detach --restart=unless-stopped --name $(CONTAINER_NAME) --publish $(PORT):80 $(IMAGE_NAME)

stop:
	docker stop $(CONTAINER_NAME)

rm:	stop
	docker rm $(CONTAINER_NAME)

bash:
	docker exec -it $(CONTAINER_NAME) /bin/bash && true

firewall:
	sudo firewall-cmd --zone=public --permanent --add-port=$(PORT)/tcp
	sudo firewall-cmd --reload
