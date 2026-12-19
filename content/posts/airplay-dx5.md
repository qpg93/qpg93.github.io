---
title: "iPhone 显示 192 kHz，为什么 DX5 II 只有 44.1？"
description: "戴着 HD 660S2 听 Apple Music，顺着 Helvum 的两根线，查清 Debian 上的 AirPlay 音乐和桌面声音各自去了哪里。"
date: 2026-12-20T00:33:00+08:00
slug: airplay-dx5
tags: [hi-fi, linux, airplay, apple-music]
author: qpg93
lang: zh-CN
draft: false
---

写这篇记录的时候，我正戴着森海塞尔 HD 660S2 听歌。耳机插在 Topping DX5 II 上，DX5 II 用 USB 连着一台 Debian 电脑。歌是从 iPhone 上的 Apple Music 选的。

点开手机播放页上的无损标志，写着 **ALAC，24 bit / 192 kHz**。抬头看一眼解码器，屏幕上是 **PCM 44.1 kHz**。

我刚折腾完 Linux 的采样率转换，怎么还差这么多？

![桌面设备示意：iPhone 通过 AirPlay 发给 Debian，电脑通过 USB 连接 DX5 II，耳机为 HD 660S2](/images/airplay/listening-desk.svg)

先把结论留给碰到同一个问题的人：这次播放时，Shairport Sync 交给 PipeWire 的声音已经是 **16 bit / 44.1 kHz**。从这里到 USB 声卡，采样率一直是 44.1 kHz。DX5 II 显示对了。

我能在 Debian 上解决的是另一个问题：别再把这份 44.1 kHz 的声音转成 48 kHz，也别让浏览器和虚拟机的声音混进耳机。要试这首歌的原生 192 kHz，得换一条播放路径。

## 从两个屏幕往中间查

平时我喜欢用 iPhone 上的 Apple Music，打开 Lossless，找专辑、切歌都用手机。我想保留这个习惯，所以让 Debian 当 AirPlay 接收端。手机不用拖着一根线，耳机线留在桌上。

要弄清楚 192 和 44.1 是怎么回事，得先分清两个屏幕各自知道什么。

| 观察位置 | 这次看到的值 | 它能说明什么 |
| --- | --- | --- |
| iPhone 的 Apple Music | ALAC，24 bit / 192 kHz | 播放页标示的曲目音质 |
| Shairport Sync 的播放流 | S16LE，双声道，44100 Hz | 接收程序交给本机音频系统的 PCM 格式 |
| PipeWire 的 DX5 II 驱动节点 | 44100 Hz | 此刻驱动这条播放路径的采样率 |
| ALSA 的 USB 播放参数 | S32_LE，双声道，44100 Hz | 电脑实际用什么格式打开 USB 设备 |
| DX5 II 屏幕 | PCM 44.1 kHz | 解码器当前收到的数字音频类型和采样率 |

ALAC 是无损压缩编码，PCM 是解码后的采样数据。看到 ALAC 变成 PCM 很正常，就像打开一张 PNG 图片后，显示器要画的是像素。真正要查的是，解码和传输过程中，哪一段还保留着原来的采样率。

这台机器装的是 Shairport Sync 4.3.7，经典 AirPlay 构建，使用 `pa` 输出后端。它通过 `pipewire-pulse` 接入 PipeWire。[这个版本的说明](https://github.com/mikebrady/shairport-sync/tree/4.3.7)写明了这个后端的输出格式，和我读到的 16 bit / 44.1 kHz 一致。

到这里，至少可以排除 PipeWire 把 192 kHz 转成了 44.1 kHz 的可能：它接手时就只剩 44.1 kHz 了。我没有测量手机发出的网络音频，没法确定上游具体在哪一步做了转换，也不能把本机的结果套到所有 AirPlay 设备上。

还有个容易看错的数字：USB 端的 `S32_LE` 是每个样本用 32 位有符号小端整数传输。16 位的数可以放进 32 位的空间里，空出来的位置不会补回录音细节。

## Helvum 里的两个 DX5 II

刚开始看 Helvum，Shairport Sync 和三个 `virt-manager` 节点都连到了内置声卡 ALC3266。左右声道没有接反，只是音乐跟着系统默认输出走了。那三个虚拟机节点标着 `pulsesink probe`，当时都处于暂停状态。

接上 USB 以后，又多了一个容易选错的地方：系统里同时有两个叫 DX5 II 的输出。一个走 USB，另一个走蓝牙。只看显示名，很难知道线到底接去了哪里。

```sh
wpctl status -n
pw-link -l
```

`-n` 让 `wpctl` 显示节点名。我要找的是以 `alsa_output.usb-Topping_DX5_II` 开头的那个，不能选 `bluez_output`。下图按两路同时播放时的 `pw-link` 结果重绘，省略了无关节点。

![Helvum 接线示意：Shairport Sync 接 USB DX5 II，桌面测试流接 ALC3266，两组都按 FL 对 FL、FR 对 FR 连接，蓝牙 DX5 II 留空](/images/airplay/helvum.svg)

在 Helvum 里手动试接，先把音量调低，断开 Shairport Sync 到旧输出的两根线，再从左边的输出端口拖到右边的播放端口：

- `output_FL` → USB DX5 II 的 `playback_FL`，左声道。
- `output_FR` → USB DX5 II 的 `playback_FR`，右声道。

不要接 `monitor_FL`、`monitor_FR`。它们是把正在播放的声音取出来用的。旧线也别留着，否则同一首歌可能同时从两处响起来。

图里的 `desktop-probe` 是验证分流时临时送进去的静音流，测试结束就消失了。平时不需要建这个节点。浏览器、提示音和虚拟机照常用默认输出，我把默认输出选回了内置声卡。

那手机和电脑的蓝牙还要开着吗？这套接法用不着。iPhone 通过 Wi-Fi 在局域网里找到 Debian，电脑再用 USB 给 DX5 II 送音频。两边都可以关蓝牙。电脑要用蓝牙键鼠的话，单独断开 DX5 II 的蓝牙连接就好。

在这台机器上，Helvum 最适合用来检查结果。要是每次开机都得打开它重新拖线，用手机点歌的方便也就没了。

## 两块声卡能不能各用各的采样率？

原来的 PipeWire 只允许 48000 Hz。这样一来，哪怕一路音乐从头到尾都是 44.1 kHz，进入这个只能跑 48 kHz 的处理路径时也得做一次采样率转换，英文叫 Sample Rate Conversion，简称 SRC。

我没有把全系统锁死在 44.1 kHz。那样碰到 48 kHz 的视频，又把问题倒了过来。

在 `~/.config/pipewire/pipewire.conf.d/60-airplay-rates.conf` 里，我保留 48 kHz 作为默认值，另外允许 44.1 kHz：

```text
context.properties = {
    default.clock.rate = 48000
    default.clock.allowed-rates = [ 44100 48000 ]
}
```

这两个数是按眼下的用途选的。DX5 II 支持的采样率远不止这两个，但在这里多填一个 `192000`，Shairport Sync 也不会多送出一个样本。

允许切换和实际切换是两回事。设备忙的时候，PipeWire 不一定会为了新来的流改变采样率。我给接收器单独加了 `node.force-rate=0`。按 [PipeWire 节点属性说明](https://docs.pipewire.org/page_man_pipewire-props_7.html)，这个属性的零有特殊含义：节点活动时按它自己的 `node.rate` 分母请求强制采样率。这里读到的是 `1/44100`。这和把全局 `clock.force-rate` 设成某个固定值不同。

如果两路声音最终都要进同一块声卡的同一个播放端口，它们总得用一套输出时钟。我这里刚好有两块声卡，能不能让它们各走各的，实际放一次就知道了。

### 一边听歌，一边放五秒钟的静音

手机继续播放。电脑上另外开一个终端，往默认输出送五秒钟的全零 PCM。特意选了 48 kHz，这样如果两路互相牵连，就有机会在读数上看到。

```sh
timeout 5 pacat --client-name=desktop-probe --stream-name=desktop-probe \
  --playback --rate=48000 --channels=2 --format=s16le --raw /dev/zero
```

先在另一个终端打开 `pw-top`，看状态是 `R` 的行。也可以在这五秒内运行 `pw-link -l` 和下面的硬件检查命令。`timeout` 到点会结束测试，这是预期行为。

![实测两条独立路径：Shairport Sync、PipeWire 和 DX5 II 均为 44100 Hz；桌面静音流和内置声卡同时工作在 48000 Hz](/images/airplay/two-clocks.svg)

这是当时 `pw-top` 里最有用的几列，设备长名缩写了：

```text
状态   RATE    ERR   FORMAT          节点
 R    48000     0    S32LE 2 48000   ALC3266
 R    48000     0    S16LE 2 48000     + desktop-probe
 R    44100     0    S32LE 2 44100   DX5 II USB
 R    44100     0    S16LE 2 44100     + Shairport Sync
```

为了不只看软件里的数字，我又往下查了一层。`aplay -l` 显示这次内置声卡是 `card 0, device 0`，DX5 II 是 `card 1, device 0`。拔插之后编号可能变，所以先查编号，再读文件。

```sh
aplay -l
grep -H -E '^(format|channels|rate):' /proc/asound/card*/pcm*p/sub*/hw_params
grep -E 'Status:|Momentary freq|Rates:' /proc/asound/card1/stream0
```

两块声卡的 `hw_params` 同时读到了不同的 `rate`：

```text
card0/pcm0p/sub0/hw_params  rate: 48000 (48000/1)
card1/pcm0p/sub0/hw_params  rate: 44100 (44100/1)
```

USB 接口还报了 `Status: Running` 和 `Momentary freq = 44100 Hz`。我最想确认的就是这一刻：桌面有一路 48 kHz 的声音在跑，耳机这边依然是 44.1 kHz。

**一定要在播放中查。** 刚插上 USB 还没放歌时，`pactl` 里 DX5 II 那一行是 `48000Hz SUSPENDED`。如果只看这一行，我会以为设置没生效。反过来，`stream0` 的 `Rates:` 列表里虽然有 `192000`，那也只是设备支持它。

## 把拖线变成插上 USB 就能用

这一段是给以后重装 Debian 的自己留的。实测版本是 PipeWire 1.4.2、WirePlumber 0.5.8、Shairport Sync 4.3.7。接收器跑在当前用户的 systemd 服务里，跟桌面用的是同一个 PipeWire 会话。

### 先定默认输出，再给音乐指定例外

用 `wpctl status -n` 查到内置声卡的 **Sink** 编号后，执行 `wpctl set-default 编号`。不要选上面一栏的 Device 编号，也不要把某次开机的编号写进脚本。

Shairport Sync 的配置在 `~/.config/shairport-sync.conf`：

```text
general = {
    name = "Debian-AirPlay";
    mdns_backend = "avahi";
    output_backend = "pa";
    interpolation = "soxr";
    dbus_service_bus = "session";
    mpris_service_bus = "session";
};
```

手机上选的是 `Debian-AirPlay`，不是蓝牙列表里的 DX5 II。`soxr` 用于同步时的时钟漂移修正。手机和 DAC 各有自己的时钟，即便都标着 44.1 kHz，跑久了也可能差几个采样。这个修正和把整首歌从 44.1 转成 48 是两件事，也意味着不能光凭采样率相同就说是 bit-perfect。

给这个服务里的接收器进程传入 `PULSE_PROP`，其中有四个属性：

| 属性 | 在这里的用途 |
| --- | --- |
| `target.object` | 用稳定的 USB 节点名找 DX5 II |
| `node.dont-fallback=true` | 找不到它时，不改投扬声器 |
| `node.dont-move=true` | 不让桌面切换默认输出时顺手把这条流也搬走 |
| `node.force-rate=0` | 活动时跟随这条流请求的采样率 |

这些属性只给 Shairport Sync，不能写成所有应用都继承的环境变量。否则浏览器也可能跟着去了耳机。

### 不开 DAC 的时候怎么办

第一次试的时候，禁止回退已经生效，扬声器确实没有响。麻烦的是，DAC 没接，接收器的 `pa` 后端却一直等着创建音频流。等了约 30 秒报 `Timeout`，服务重启，又等一遍。

最后把启动顺序倒过来：先让 `pw-link -m -i` 监听播放端口，等 USB 输出的左右声道都出现，再启动接收器。这样关掉 DAC 时，手机上暂时看不到 `Debian-AirPlay`，也不用担心下一首歌突然从电脑外放。

{{< reading-note "展开：监听端口的脚本、systemd 配置和生效方法" >}}

这份配置假定已有可用的用户级 `shairport-sync.service`、Avahi、`pipewire-pulse` 和支持 `pa`、`soxr` 的 Shairport Sync。用 `shairport-sync -V` 看构建选项，先备份原配置。若已有系统级接收器，别让两份服务抢同一个端口。

脚本放在 `~/.local/libexec/shairport-dx5`。下面的 `sink` 是我这台机器的完整节点名。换设备或声卡配置文件后，需要对照 `pw-link -i` 改成自己的名字。`=` 表示启动时已经存在，`+` 和 `-` 分别表示新增和移除。

```bash
#!/bin/bash
set -eu
sink=alsa_output.usb-Topping_DX5_II-00.HiFi__Headphones__sink
left=- right=-
exec 3< <(/usr/bin/stdbuf -oL /usr/bin/pw-link -m -i)
while read -r event port <&3; do
    case "$port" in
        "$sink:playback_FL") left=$event ;;
        "$sink:playback_FR") right=$event ;;
        *) continue ;;
    esac
    [[ $left != - && $right != - ]] || continue
    PULSE_PROP="target.object=$sink node.dont-fallback=true node.dont-move=true node.force-rate=0" "$@" 3<&- &
    receiver=$!
    trap 'wait "$receiver" || :; exit 0' TERM
    (
        while read -r event port <&3; do
            if [[ $event == - && ( $port == "$sink:playback_FL" || $port == "$sink:playback_FR" ) ]]; then
                exit 0
            fi
        done
        exit 1
    ) &
    wait -n "$receiver" "$!"
    exit $?
done
exit 1
```

这个脚本由服务调用，`"$@"` 是后面传入的接收器命令。监听进程或接收器退出后，systemd 负责收尾并重新进入等待状态。覆盖配置放在 `~/.config/systemd/user/shairport-sync.service.d/60-dx5.conf`：

```ini
[Unit]
After=wireplumber.service

[Service]
ExecStart=
ExecStart=/bin/bash %h/.local/libexec/shairport-dx5 /usr/bin/shairport-sync -c %h/.config/shairport-sync.conf
KillMode=control-group
TimeoutStopSec=5s
Restart=always
RestartSec=2
```

空的 `ExecStart=` 用来清掉原来的启动命令。以下操作会打断接收器播放，先暂停。PipeWire 的配置文件在下次启动时生效；这次我用 `pw-metadata` 先把同样的允许列表应用到当前会话，不需要中途重启整个桌面的音频服务。

```sh
pw-metadata -n settings 0 clock.allowed-rates '[ 44100 48000 ]'
systemctl --user daemon-reload
systemctl --user restart shairport-sync.service
journalctl --user -u shairport-sync.service -n 20 --no-pager
```

要撤销，先停接收器，移走自己新增的两个 `.conf` 片段，恢复原来的 `shairport-sync.conf` 和默认输出，执行 `systemctl --user daemon-reload` 后重新登录。当前会话临时写入的采样率设置会在 PipeWire 重启后消失。恢复旧音量前留意下面的 150% 问题。

{{< /reading-note >}}

## 耳机戴上之前，先查那次 150%

比起 44.1 和 48 的区别，这次更值得先处理的是音量。WirePlumber 记住的 DX5 II 耳机输出，左右声道的 `channelVolumes` 竟然都是 `3.375`。按这套桌面音量的三次方关系，`1.5³ = 3.375`，对应界面上的 **150%**，增益约为 **+10.6 dB**。录音里接近满幅的峰值就有削波风险。

我把这条输出恢复到 100%，接上真机后又查了一次，USB 输出和 Shairport Sync 播放流都显示 `0.00 dB`。这只说明这两个软件音量环节没有额外放大。接收器当时报告的 AirPlay 音量是 `-20`，手机端的音量控制还在起作用。

**100% 不是建议的耳机听音响度。** 切换输入、换线或调整软件音量前，先摘下 HD 660S2，把 DX5 II 的硬件音量调低。确认选中了耳机输出，再从小音量开始。不能为了追求数字上的“直通”，戴着耳机直接把手机和耳放一起推满。

## 如果真想让这首歌跑到 192 kHz

我给自己留了两种用法。

**平时用手机点歌**，继续走 AirPlay。现在这条路，44.1 kHz 到了 USB 端还是 44.1 kHz，桌面的提示音也有自己的去处。已经拿到 44.1 的数据，再用软件升到 192，解码器的数字会变，之前没有传过来的信息不会回来。

**要验证这首歌的高解析度版本**，我会把 DX5 II 的 USB 数据线从电脑换到 iPhone，让手机直接把它当外置 DAC。下面是准备做的对照，还没有把直连结果算进这次实测：

1. 在 iPhone 的“设置 → App → 音乐 → 音频质量”里打开无损，确认实际使用的网络或下载选项是高解析度无损。旧的低音质下载不会自动变成高解析度版本，需要移除下载再重新下载。
2. 先暂停，调低耳放音量。USB-C 机型用能传数据、两端接口匹配的线；Lightning 机型可用闪电转 USB 3 相机转换器接 DAC 的 USB 数据线，必要时给转换器供电。
3. DX5 II 选择 USB 输入，iPhone 停止向 `Debian-AirPlay` 投送，确认音频输出已经改为有线 DAC。重播同一首标着 24 bit / 192 kHz 的歌，再看面板。
4. 再挑一首标着 44.1 kHz 的歌，看看读数会不会跟着换。两首都显示 192 kHz，反倒要查有没有固定升采样。读数跟着换也只能验证采样率，不能证明每个样本逐位相同。

[Apple 的无损音频说明](https://support.apple.com/zh-cn/118295)提到，iPhone 听高于 48 kHz 的歌曲需要外接数模转换器。桌上本来就有这台解码器。关键在于，走 AirPlay 的时候，USB 线另一头接的是 Debian，不是 iPhone。

以后再看到 DX5 II 上的 `PCM 44.1 kHz`，我会先看一眼那根 USB 线插在哪儿。
