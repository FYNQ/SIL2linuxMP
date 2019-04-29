#!/bin/bash
set -o errexit && set -o pipefail
diff --unified /dev/stdin <(git log --format='%an <%ae>%n%cn <%ce>' | sort | uniq) <<EOF
Astrid Spura <aspura@rack0slot6.osadl.org>
Astrid Spura <astrid.spura@osadl.org>
Carsten Emde (Work) <Carsten.Emde@osadl.org>
Georg Schiesser <georg.schiesser@opentech.at>
Georg Schiesser <george.schiesser@gmail.com>
Nicholas Mc Guire <der.herr@hofr.at>
Nicholas Mc Guire <hofrat@osadl.org>
Siro Mugabi <siromugabi@gmail.com>
siro <siromugabi@gmail.com>
EOF
