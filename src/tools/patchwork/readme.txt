The patchwork directory just contains needed to be modified to make it work
with opentech mail server and getmail.

# Clone patchwork

$ git clone https://github.com/getpatchwork/patchwork.git

# Add Dockerfile

Location patchwork/tools/docker

## top of file

ENV EMAIL_HOST 192.168.2.202
ENV EMAIL_PORT 25

## bottom of file

RUN mkdir -p /home/patchwork/getmail
COPY tools/getmailrc /home/patchwork/getmail/getmailrc

# Add getmail/getmailrc

Location: patchwork/tools/
Files: getmail, getmailrc

# Cron job

the machine where the patchwork container is running on needs a cron job to
check if new mails arrived periodically.

execute:  python3 manage.py --start

