---
title: "桌面听歌配置"
description: "在 iPhone 上点歌，用一副开放式耳机听相隔四十一年的两版《The End of the World》。"
date: 2026-12-20T00:33:00+08:00
slug: airplay-dx5
tags: [hi-fi, linux, airplay, apple-music]
author: qpg93
lang: zh-CN
draft: false
---

原本只想查一件事：《The End of the World》的原唱是谁？

答案是 Skeeter Davis。她在 1962 年唱了这首歌。听完原唱，我又想找个男声的版本，最好伴奏丰富些，鼓和贝斯也好听。就这么找到了 John Mellencamp 在 2003 年录的那一版。

太好听了。听着听着，脑子里冒出一句话：真挚的情感，优美的旋律，穿越时光老人的无情走廊。

写这篇记录的时候，我正戴着耳机听歌。歌在 iPhone 上选，耳机线却插在桌上一个带旋钮的小盒子里。手机和盒子之间，还隔着一台电脑。

## 耳机和那个小盒子

![左边是森海塞尔 HD 660S2 开放式耳机，右边是拓品 DX5 II 解码耳放，面板上有耳机插孔、显示屏和音量旋钮](/images/airplay/listening-desk.svg)

我戴的是森海塞尔的 [HD 660S2](https://www.sennheiser-hearing.com/en-US/p/hd-660s2/)，一副有线的**开放式耳机**。两只耳罩把耳朵整个包住，背面却是敞开的。隔着一层细密的金属网，隐约能看见里面的发声单元。

振膜背面的声音能透过网罩传出去。旁边的人能听见一点我在放什么，我也听得见屋里的动静。安静的时候坐在桌前听，正合适。要是想在地铁上隔绝噪声，就选错了。

耳机线的另一头接着拓品的 [DX5 II](https://www.toppingaudio.com/product-item/dx5-ii)。这个小盒子里装着两样东西：**解码器和耳放**。

电脑从 USB 送来的是一串数字。解码器（也叫数模转换器，简称 DAC）把它们还原成随音乐起伏的模拟电信号。耳放把信号放大，驱动耳机里的振膜。到了耳边，才是人声，是鼓点，是一根贝斯弦拨响以后慢慢收住的尾音。

HD 660S2 的标称阻抗是 300 欧姆，耳放得有足够的输出电压。平时调音量，伸手就能摸到 DX5 II 右边的大旋钮。换输入或换耳机之前，记得先把它拧小。

## 在 Apple Music 里挑一版来听

我喜欢在 iPhone 上用 Apple Music 找歌。搜一个歌名，原唱、翻唱、现场版，能排出长长一列。点进专辑，封面下面有时还跟着几个小标志。

拿我想听的那一下鼓来说。同一位鼓手、同一次演奏，隔几年重新发行，鼓点和人声之间的强弱对比也可能变了，差别有时就出在母带上。[Apple Digital Masters](https://www.apple.com/apple-music/apple-digital-masters/) 是苹果自己的母带标识，表示这份录音符合苹果对母带制作和交付的要求。至于更喜欢哪一版，还得放来听听。

有些专辑还有[杜比全景声](https://support.apple.com/zh-cn/109354)版本。切到支持杜比全景声的空间音频，能听到另一种混音。比如那一下鼓从什么方向传来，和声离主唱有多远，都可以重新安排。我这套桌面耳机听的是双声道立体声。

那**无损**保留的是什么？假如鼓点在做母带时已经被压轻了，无损也变不回去。Apple Music 用苹果无损音频编码（ALAC）把音乐压缩起来，解开以后，能一模一样地还原出送去压缩的那份数字音频。

在 iPhone 的「设置 → App → 音乐 → 音频质量」里打开[无损音频](https://support.apple.com/zh-cn/118295)，可以分别给在线播放和下载选音质。「无损」最高到 24 bit / 48 kHz，「高解析度无损」最高到 24 bit / 192 kHz。这里选的是上限。曲目本身有没有这个规格是一回事，耳机线另一头的设备能不能收到，又是另一回事。

## 手机点歌，耳机线留在桌上

要是把 DX5 II 直接接到手机上，每次拿起手机，都会牵动桌上的 USB 线。于是我把这根线留给了电脑。

![iPhone 通过局域网把音乐送到 Debian 电脑，电脑经 USB 连接 DX5 II，经过数模转换和放大，声音沿耳机线送到 HD 660S2](/images/airplay/signal-path.svg)

电脑跑的是 Debian。上面有个叫 Shairport Sync 的程序，让它在局域网里成为一台 AirPlay 接收器。点开手机的音频输出列表，选中 `Debian-AirPlay`，音乐就从手机经 Wi-Fi 送到了电脑。无线的是这一段。电脑到解码器走 USB，解码器到耳机还是那根耳机线。

在电脑看来，DX5 II 就是一块外接声卡。电脑自己还有一块内置声卡。用 Debian 上管声音的 PipeWire，可以让两块声卡分工：把内置声卡选作默认输出，浏览器、虚拟机和系统提示音就走这边。唯独 AirPlay 的音乐，我指定它走 DX5 II。

还有个小安排：只有接上 DX5 II，电脑才会开始接收音乐。关掉它，手机上的 `Debian-AirPlay` 也就跟着消失了，下一首歌不会突然从电脑扬声器里放出来。

开放式耳机挡不住屋里的声音。不过，至少可以让电脑的提示音别直接混进歌里。

## 同一首歌，两个屏幕

有一次听歌，点开 Apple Music 播放页上的无损标志，手机写着 **ALAC，24 bit / 192 kHz**。抬头一看，桌上的 DX5 II 显示的却是 **PCM 44.1 kHz**。

手机写的是曲目的音质，DX5 II 显示的是此刻 USB 线上送来的声音。PCM 是解开压缩后的一连串采样值。每秒、每个声道送来 44,100 个这样的值，屏幕就显示 44.1 kHz。

两个屏幕之间还有一站。我用的[这版 Shairport Sync](https://github.com/mikebrady/shairport-sync/tree/4.3.7) 接收的是经典 AirPlay 音频。音乐交到 PipeWire 手里时，已经是 **16 bit / 44.1 kHz** 的立体声了。至于在这之前哪一步换了采样率，光看这两个屏幕还说不准。

另一个问题就有意思了。音乐是 44.1 kHz，电脑上放的视频常用 48 kHz。要是同时播放，谁迁就谁？

![同时播放实测：AirPlay 音乐通过 USB 送到 DX5 II，保持 44.1 kHz；桌面静音测试流通过内置声卡 ALC3266，保持 48 kHz](/images/airplay/two-clocks.svg)

在这台电脑上，谁也不用迁就谁。两块声卡各有自己的时钟，PipeWire 允许它们各自选用合适的采样率。上图是两路同时播放时的读数。为了不打扰听歌，桌面那一路特意放了五秒钟的静音。

后来，绕开 AirPlay，用电脑直接播放本地的 FLAC 音频，DX5 II 的 USB 采样率跟着从 96 kHz 换到 192 kHz，又换回 44.1 kHz。

这三段音频倒有一样东西完全相同：全是静音。

平时找歌，我就用 AirPlay。哪天想听 Apple Music 里那份 192 kHz 的版本，可以把 USB 线从电脑换到 iPhone，让手机[直接连接外置 DAC](https://support.apple.com/zh-cn/118295)。这条接法我还没拿同一首歌做过对照。

## 再听一遍《The End of the World》

![同一首歌的两次录音：Skeeter Davis 的 1962 年原唱与 John Mellencamp 收录在 2003 年专辑 Trouble No More 中的翻唱，唱片为示意图](/images/airplay/two-recordings.svg)

[Skeeter Davis 的原唱](https://music.apple.com/us/album/the-end-of-the-world/258618389?i=258619200)里，我最喜欢的是她问得那么轻。太阳为什么还在照耀，海浪为什么还在往岸上涌？一个人走了，怎么连天亮的时辰都没变？

换到 [John Mellencamp 的版本](https://music.apple.com/hk/album/the-end-of-the-world/1769516811?i=1769516820)，我原本是冲着男声、鼓和贝斯去的。可听到那把带着沙砾的嗓子唱起同样的疑问，又觉得有点心酸。一个听起来已经历过那么多事的人，碰上爱人离开，还是想不明白，第二天早上怎么一切照旧。

两次录音隔了四十一年。从这一版回到那一版，我只要在手机上轻轻点一下。
