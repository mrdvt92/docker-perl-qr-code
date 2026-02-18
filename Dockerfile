FROM almalinux:9

RUN echo "Install from repos"
RUN dnf -y install epel-release
RUN dnf config-manager --set-enabled crb
RUN yum -y update
RUN yum -y install https://linux.davisnetworks.com/el9/updates/mrdvt92-release-8-3.el9.mrdvt92.noarch.rpm

RUN yum -y install httpd
RUN yum -y install 'perl(MIME::Base64)'
RUN yum -y install 'perl(Imager::QRCode)'
RUN yum -y install 'perl(vCard)'
RUN yum -y install 'perl(CGI::Widgets)' #2.04

COPY ./ServerName.conf /etc/httpd/conf.d/
COPY ./index.html /var/www/html/
COPY ./qr.cgi /var/www/cgi-bin

EXPOSE 80

CMD ["/usr/sbin/httpd", "-D", "FOREGROUND"]
