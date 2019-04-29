#!/bin/bash

## set -o xtrace
set -o errexit
set -o pipefail

export LC_ALL=C TZ=UTC
export GIT_DIR=/home/georg/linux-stable.git

test $# -eq 2

## 1:min 2:q25 3:q50 4:q75 5:max 6:mean 7:stddev 8:skewness 9:kurtosis
git blame --line-porcelain $1 -- $2 | grep ^committer-time | cut --bytes 16- >/tmp/octave-x
octave --quiet --eval 'x=load("-ascii","/tmp/octave-x"); y=transpose(statistics(x)); save("-ascii","/tmp/octave-y","y")'
cat /tmp/octave-y
octave --quiet --eval 'x=load("-ascii","/tmp/octave-x"); y=transpose(statistics(x)); arrayfun(@(t) strftime("%F",localtime(t)), y(1:6), "UniformOutput", false)'
## ((1900+x.year)*100+x.mon+1)*100+x.mday
octave --quiet --eval 'x=load("-ascii","/tmp/octave-x"); y=transpose(statistics(x)); arrayfun(@(t) ((1900+localtime(t).year)*100+localtime(t).mon+1)*100+localtime(t).mday, y(1:6))'

exit 0
