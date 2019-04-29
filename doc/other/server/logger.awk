#!/usr/bin/awk --file

## Usage: BACKUP first (nohup.out and sil.txt)
## nohup ./logger.awk &
## TODO: add info from /root/ChangeLog concerning .ssh/authorized_keys
## NOTES: netcat bash sed CRLF
## bash: redirect stdin and stdout to localhost ircd
## exec 3<>/dev/tcp/127.0.0.1/6667 0<&3 1>&3 ## 2>&1

## send lines back to the server. and always flush all output streams.
function send(message) {
	printf("%s\n", message) |& SERVICE
	fflush()
}

BEGIN {
	NICK = "logger"
	DESCRIPTION = "simple irc #sil log bot"
	CHANNEL = "#sil"
	LOGFILE = "sil.txt"
	SERVICE = "/inet/tcp/0/127.0.0.1/6667" ## localhost ircd

	## irc login
	send("NICK " NICK)
	send("USER " NICK " mode unused :" DESCRIPTION)
	send("JOIN " CHANNEL)
	send("NAMES")

	## receive lines from the server
	while ((SERVICE |& getline) > 0) {
		## YYYY-MM-DD HH:MM:SS ## systime()
		msg = strftime("%F %T") " " $0
		print msg
		print msg >> LOGFILE
		fflush()

		## respond to keep-alive PING-PONG
		if (/^PING/)
			send("PONG" substr($0,5))
	}

	## proper shutdown in case of EOF
	close(SERVICE)
}
