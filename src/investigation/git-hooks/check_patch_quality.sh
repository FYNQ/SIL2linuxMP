#!/bin/bash
#

#$1 = author name
#$2 = from (hash / tag)
#$3 = to (has/tag)

HASHES=$(git log --no-merges --format="%H" --author=$1 $2..$3)

for HASH in $HASHES; do
	echo $HASH
	BODY=$(mktemp)
	git log -1 "$HASH" > $BODY

	# Test if Signed-off-by is present:

	if ! egrep "Signed-off-by" $BODY > /dev/null; then
		echo >&2 "ERROR: Missing Signed-off-by! COMMIT REJECTED!"
	fi

	# This example catches duplicate Signed-off-by lines.
	# NOTE: The following 5 lines are part of the compit-msg.sample example
	# that is put into git repos by default.
	test "" = "$(grep '^Signed-off-by: ' "$BODY" |
		 sort | uniq -c | sed -e '/^[ 	]*1[ 	]/d')" || {
		echo >&2 ERROR: Duplicate Signed-off-by lines.
	}

	# Check for leading spaces in the Subject Line (those are not allowed)
	SUBJECT=$(mktemp)
	git log --format="%s" -1 "$HASH" > $SUBJECT
	# Test if leading space in subject line:
	if egrep "^ " $SUBJECT > /dev/null; then
		echo >&2 "ERROR: Leading Space(s) in Subject Line! COMMIT REJECTED!"
	fi

	# Check for period at the end of the Subject Line (those are not allowed)
	# Test if leading space in subject line:
	if egrep "\.$" $SUBJECT > /dev/null; then
		echo >&2 "ERROR: No Periods allowed at end of Subject Line! COMMIT REJECTED!"
	fi

	# Check for exclamation mark at the end of the Subject Line (not allowed)
	# Test if leading space in subject line:
	if egrep "!$" $SUBJECT > /dev/null; then
		echo >&2 "ERROR: No exclamation marks allowed at end of Subject Line! COMMIT REJECTED!"
	fi

	# Check length of Subject Line
	NRCHARS=$(wc -m "$SUBJECT" | cut -d " " -f1 )
	if test $NRCHARS -ge 80; then
		echo >&2 ERROR: Line too long: $NRCHARS characters while only 80 are allowed.
	fi
	if test $NRCHARS -ge 60; then
		echo >&2 WARNING: Your subject lines are getting long.
		echo >&2 WARNING: *PLEASE* consider using shorter subjects next time.
	fi

	# Check if a colon is in the subject line. Colons are used as
	# separators between prefix/category and the change message.
	# If no colon is present, then *probably* no prefix is present.
	if ! egrep ":" $SUBJECT > /dev/null; then
		echo >&2 "WARNING: No colon in subject -- no Prefix?"
	fi

	# Subject mentions a Fix -- is there a Fixes: Tag?
	# if not --> should there be one?
	if egrep -i "fix" $SUBJECT > /dev/null; then
		if egrep -i "Fixes: [a-f0-9]+" $SUBJECT > /dev/null; then
			echo >&2 "WARNING: Subject metions this is a fix, but there is no Fixes: tag in the body."
		fi
	fi

	rm $SUBJECT
	rm $BODY
done
