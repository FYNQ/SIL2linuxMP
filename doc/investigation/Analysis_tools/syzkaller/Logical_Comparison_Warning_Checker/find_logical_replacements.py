#!/usr/bin/env python3

import logging
import os
import re
import sys

logging.basicConfig(level=logging.WARN)
logger = logging.getLogger('Logical Patch Finder')

def line_differs_by_symbol(line1, line2, symbol):
	"""Returns True if line1 and line2 only differ by a single & (or other symbol)"""
	# FIXME: what if the bugfix also introduced a linebreak or some other changes in that line?
	if abs(len(line1) - len(line2)) > 1:
		return False

	for i in range(len(line1)):
		a = line1[i]
		b = line2[i]
		if a == b:
			continue
		else:
			if a == symbol:
				return line1[i+1:] == line2[i:]
			if b == symbol:
				return line2[i+1:] == line1[i:]
			return False
	logger.debug("Warning: Lines don't differ at all:\n" + line1 + "\n" + line2)
	return False


def find_occurrences(prefix, regex, hunk):
	"""Returns all lines starting with given prefix that match given regex
	Prefix is removed in returned lines.
	"""
	return [line[1:] for line in hunk.split("\n") if re.search(regex, line) and line[0] == prefix]


def evaluate_hunk(fname, cname, hunk, symbol):
	"""Looks at hunk with name c in file f. If it matches our criteria, its name and corresponding file get printed.
	For now, we only look at a replacement of && with &
	"""

	# search for all additions of lines with &
	plu_syms = find_occurrences('+', r"[\s^]" + re.escape(symbol) + r"[\s$]", hunk)

	# search for all removals of lines with &&
	min_dsyms = find_occurrences('-', r"[\s^]" + re.escape(symbol*2) + r"[\s$]", hunk)

	# compare if the additions and removals correspond to each other
	for line1 in min_dsyms:
		for line2 in plu_syms:
			if line_differs_by_symbol(line1, line2, symbol):
				print(fname, cname)


def main(path):
	for fname in os.listdir(path):
		with open(os.path.join(path, fname), "r") as f:
			hunk_name = None
			hunk = ""
			# Split file into hunks
			for line in f:
				if line[0:2] == "@@":
					if hunk_name:
						# evaluate hunk individually
						evaluate_hunk(fname, hunk_name, hunk, '&')
						evaluate_hunk(fname, hunk_name, hunk, '|')
					hunk_name = line
					hunk = ""
				else:
					hunk += line
			# last hunk also needs to be evaluated
			evaluate_hunk(fname, hunk_name, hunk, '&')
			evaluate_hunk(fname, hunk_name, hunk, '|')


if __name__ == "__main__":
	if len(sys.argv) < 2:
		print("Not enough arguments!")
		print("Usage:", sys.argv[0], "path", "[DEBUG]")
	if len(sys.argv) > 2 and sys.argv[2] == "DEBUG":
		logger.setLevel(logging.DEBUG)
		logger.debug("Debugging Output enabled")
	main(sys.argv[1])


def selftests():
	hunk = """  	pn[4] = extiv[1];
		pn[5] = extiv[0];

	-	if (memcmp(pn, ptk_pn->q[queue].pn[tid],
	-		   IEEE80211_CCMP_PN_LEN) <= 0)
	+	res = memcmp(pn, ptk_pn->q[queue].pn[tid], IEEE80211_CCMP_PN_LEN);
	+	if (res < 0)
	+		return -1;

	+	if (!(stats->flag & RX_FLAG_AMSDU_MORE))
	-	if (!(stats->flag && RX_FLAG_AMSDU_MORE))
	-		memcpy(ptk_pn->q[queue].pn[tid], pn, IEEE80211_CCMP_PN_LEN);
	+	memcpy(ptk_pn->q[queue].pn[tid], pn, IEEE80211_CCMP_PN_LEN);
		stats->flag |= RX_FLAG_PN_VALIDATED;

		return 0;
	"""

	plu_ands = ['\tif (!(stats->flag & RX_FLAG_AMSDU_MORE))']
	min_aands = ['\tif (!(stats->flag && RX_FLAG_AMSDU_MORE))']

	print(line_differs_by_symbol(plu_ands[0], min_aands[0]))
