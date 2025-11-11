#!/bin/sh
ffmpeg -y -i $1 -vf scale=1440:1080:flags=neighbor -c:v h264_amf -qp 0 -pix_fmt yuv444p -c:a copy $2
