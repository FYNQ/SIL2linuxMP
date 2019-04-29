FROM debian:jessie
RUN apt-get update && apt-get --assume-yes install \
	git \
	apache2 \
	python2.7 \
	sqlite3 \
	wget \
	unzip \
	libapache2-mod-wsgi \
	libapache2-mod-proxy-html \
	vim \
  && apt-get clean

RUN ln -s /etc/apache2/mods-available/proxy_http.load /etc/apache2/mods-enabled/proxy_http.load
RUN a2enmod ssl
RUN a2enmod proxy
RUN a2enmod proxy_http
RUN a2enmod wsgi
RUN mkdir /etc/apache2/ssl
ADD ./web2py.conf /etc/apache2/sites-available/web2py.conf
RUN a2dissite 000-default
RUN a2ensite web2py

# Clone the HAZOPtool repo into the image
RUN mkdir /root/.ssh
ADD ./OSADL_RO /root/.ssh/OSADL_RO
RUN chmod 600 /root/.ssh/OSADL_RO
ADD ./OSADL_RO.pub /root/.ssh/OSADL_RO.pub
ADD ./ssh-config /root/.ssh/config
ADD ./known_hosts /root/.ssh/known_hosts
RUN mkdir /HT
RUN git clone ssh://projects.osadl.org/HAZOPtool /HT/HAZOPtool
RUN cd /HT/HAZOPtool \
 && bash install_HAZOPtool.sh \
 && cp /HT/HAZOPtool/web2py/handlers/wsgihandler.py /HT/HAZOPtool/web2py/ \
 && chmod a+x /HT/HAZOPtool/web2py/wsgihandler.py \
 && chown -R www-data:www-data /HT/

RUN mkdir /hazop_repos

CMD service apache2 start \
 && tail -f /var/log/apache2/error.log
