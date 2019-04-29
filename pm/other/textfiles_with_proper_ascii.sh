#!/bin/bash
set -o errexit && set -o pipefail
## FIXME grep will fail if nothing is found, so we use a subshell
diff /dev/null <(find -path ./.git -prune -or -type f -print | xargs grep -IlP '[^\x09 -~]')
