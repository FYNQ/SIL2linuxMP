#!/bin/bash
ssh -N -T -L 6667:127.0.0.1:6667 -p 2200 tunnel@projects.osadl.org
