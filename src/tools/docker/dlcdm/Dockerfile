FROM debian:jessie
RUN apt-get update && apt-get --assume-yes install \
	apache2 \
	libapache2-mod-fcgid \
	libapache2-mod-wsgi-py3 \
	git \
	python3-pip \
	postgresql \
	postgresql-server-dev-9.4 \
	zlib1g-dev \
	memcached \
	libmemcached-dev \
 && apt-get clean
RUN pip3 install pylibmc django psycopg2

# Clone the SIL2LinuxMP repo into the image
RUN mkdir /root/.ssh
ADD ./OSADL_RO /root/.ssh/OSADL_RO
RUN chmod 600 /root/.ssh/OSADL_RO
ADD ./OSADL_RO.pub /root/.ssh/OSADL_RO.pub
ADD ./ssh-config /root/.ssh/config
ADD ./known_hosts /root/.ssh/known_hosts
RUN git clone ssh://projects.osadl.org/SIL2LinuxMP /root/SIL2LinuxMP

# setup the webserver
ADD ./django.conf /etc/apache2/sites-available/django.conf
RUN a2ensite django
RUN a2dissite 000-default
ENV APACHE_RUN_USER www-data
ENV APACHE_RUN_GROUP www-data
ENV APACHE_LOG_DIR /var/log/apache2
#ENV PYTHONPATH /usr/share/pyshared
CMD chown -R postgres:postgres /var/lib/postgresql \
 && service postgresql start \
 && cp -R /root/SIL2LinuxMP/src/tools/dlcdm /var/www \
 && chown -R www-data:www-data /var/www \
 && su postgres -c "psql -c \"CREATE USER dlcdm WITH PASSWORD 'dlcdm';\"" \
 && su postgres -c "psql -c \"CREATE DATABASE dlcdm_db;\"" \
 && service memcached start \
 && service apache2 start \
 && cd /var/www/dlcdm && python3 manage.py migrate && cd - \
 && tail -f /var/log/apache2/error.log
# && /usr/sbin/apache2ctl -D FOREGROUND
