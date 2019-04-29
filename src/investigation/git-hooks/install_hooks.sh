#!/bin/bash

HOOKPATH=$(pwd)
ln -s $HOOKPATH/commit-msg ../../../.git/hooks/commit-msg 
