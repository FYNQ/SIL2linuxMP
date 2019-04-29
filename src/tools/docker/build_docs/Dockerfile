FROM debian:jessie

RUN mkdir /root/.ssh
ADD ./OSADL_RO /root/.ssh/OSADL_RO
RUN chmod 600 /root/.ssh/OSADL_RO
ADD ./OSADL_RO.pub /root/.ssh/OSADL_RO.pub
ADD ./ssh-config /root/.ssh/config
ADD ./known_hosts /root/.ssh/known_hosts

RUN apt-get update && apt-get --assume-yes install \
	git \
	gnuplot \
	graphviz \
	inkscape \
        netcat-openbsd \
        biber \
	python3 \
	python3-pip \
	texlive \
	texlive-fonts-extra \
	texlive-latex-extra \
	texlive-bibtex-extra \
	texlive-science \
	transfig \
  && apt-get clean
RUN pip3 install graphviz

RUN echo "deb http://opentech.at/repos/apt/debian jessie main" >> /etc/apt/sources.list
ADD ./SIL2LinuxMP_APT.gpg.key /root/SIL2LinuxMP_APT.gpg.key
RUN apt-key add /root/SIL2LinuxMP_APT.gpg.key
RUN apt-get update && apt-get --assume-yes install \
	rmtoo \
	ogsn \
  && apt-get clean

# Clone the SIL2LinuxMP repo into the image
RUN git clone --recursive ssh://projects.osadl.org/SIL2LinuxMP /root/SIL2LinuxMP

CMD if [ "$COMPANY" = "intel" ] ; then \
       echo "ProxyCommand nc -X 5 -x proxy-socks.fm.intel.com:1080 %h %p" >> /root/.ssh/config; \
       export http_proxy=http://proxy-chain.intel.com:911 ; \
       export https_proxy=http://proxy-chain.intel.com:912 ; \
    fi \
 && rm -rf /build/SIL2LinuxMP \
 && cp -R /root/SIL2LinuxMP /build \
 && cd /build/SIL2LinuxMP \
 && git pull \
 && bash build_all_docs.sh
