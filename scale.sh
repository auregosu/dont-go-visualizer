ffmpeg -y -i output.mp4 -vf scale=1440:1080:flags=neighbor -c:v h264_amf -qp 0 -pix_fmt yuv444p -c:a copy output2.mp4
