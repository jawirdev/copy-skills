#!/usr/bin/env bash
# Only for the isolated CI fixture. Never auto-install a user toolchain.
set -euo pipefail
cd "${RUNNER_TEMP:?}"
mkdir source-check
cd source-check
export GNUPGHOME="$PWD/keyring"
mkdir -m 700 "$GNUPGHOME"
base=https://ffmpeg.org/releases/ffmpeg-9.1.tar.xz
curl --retry 2 --max-time 120 -fsSLO "$base"
curl --retry 2 --max-time 60 -fsSLO "$base.asc"
curl --retry 2 --max-time 60 -fsSLO https://ffmpeg.org/ffmpeg-devel.asc
echo '1a4d394ae63d190a526cd052eb4415c156b5c5e2df37efab41a7de0b8fde2433  ffmpeg-9.1.tar.xz' | sha256sum -c -
gpg --batch --import ffmpeg-devel.asc
gpg --batch --status-fd 1 --verify ffmpeg-9.1.tar.xz.asc ffmpeg-9.1.tar.xz > status
grep -F '[GNUPG:] VALIDSIG FCF986EA15E6E293A5644F10B4322F04D67658D8 ' status
tar -xf ffmpeg-9.1.tar.xz
cd ffmpeg-9.1
./configure --disable-everything --disable-network --disable-autodetect --disable-doc \
  --disable-ffplay --disable-debug --enable-gpl --enable-libx264 --enable-zlib \
  --enable-protocol=file,pipe --enable-parser=h264,aac,png \
  --enable-muxer=mp4,null,hash,pcm_f32le,rawvideo --enable-demuxer=mov,wav,pcm_f32le,png_pipe,image2 \
  --enable-decoder=png,h264,aac,pcm_s16le,pcm_f32le --enable-encoder=libx264,aac,pcm_s16le,pcm_f32le,rawvideo,wrapped_avframe \
  --enable-filter=null,anull,scale,format,trim,atrim,concat,fps,setpts,asetpts,setsar,settb,pad,tpad,aresample,aformat,volume,afade,adelay,amix,apad,alimiter,ebur128,signalstats,metadata,ametadata,asettb,astats,asetnsamples,silencedetect
make -j"$(nproc | awk '{print ($1>4 ? 4 : $1)}')" ffmpeg ffprobe > build.log
ldd ./ffmpeg
./ffmpeg -hide_banner -protocols
./ffmpeg -hide_banner -demuxers
./ffmpeg -hide_banner -bsfs
grep -q '^#define CONFIG_SETTS_BSF 0$' config_components.h
grep -q '^#define CONFIG_CAF_DEMUXER 0$' config_components.h
grep -q '^#define CONFIG_NETWORK 0$' config.h
echo "$PWD" >> "$GITHUB_PATH"
