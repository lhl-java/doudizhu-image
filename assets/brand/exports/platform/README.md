# 《道友请出牌》平台应用图标

[预览](review.png)展示桌面端和网页的小像素结果、macOS 的透明边，以及手机系统遮罩的模拟效果。[逐文件清单](manifest.json)记录尺寸、格式、哈希和派生来源。预览供真人审核。

| 平台 | 文件与用途 |
| --- | --- |
| Windows | [DaoYou.ico](windows/DaoYou.ico) 含 16、20、24、32、40、48、64、96、128、256 px 的内嵌帧，供启动器、可执行文件和快捷方式。 |
| macOS | [DaoYou.icns](macos/DaoYou.icns) 含 16–1024 px 的内嵌帧及 Retina 变体，可用作应用包资源图标。 |
| iOS / iPadOS | [AppIcon.appiconset](ios/AppIcon.appiconset/) 含 1024 px 不透明原色图标和 Xcode 元数据，可生成各用途尺寸和系统外观。 |
| Android | [res](android/res/) 含 API 26+ 自适应前景和玉绿背景、资源引用 XML 和五种密度的常规启动图标。前景在 108 dp 画布的居中 66 dp 内。 |
| HarmonyOS NEXT | [AppScope 媒体](harmonyos/AppScope/resources/base/media/) 提供 1024 px 前景、背景与分层描述，资源名为 `$media:daoyou_launcher`。[启动窗素材](harmonyos/entry/src/main/resources/base/) 提供 `$media:daoyou_start` 居中徽章及 `$color:daoyou_start_background` 背景色。 |
| WebGL | [favicon.ico](web/favicon.ico) 供浏览器标签页，[apple-touch-icon.png](web/apple-touch-icon.png) 供移动端书签。小游戏后台图标可从[通用 PNG](../manifest.json)选取合适尺寸。 |

19 个发布文件均从 [品牌原画](../../app-icon.png) 派生，Windows 与 Web 的 16–32 px 帧收紧到人物和手牌。Android 和 HarmonyOS 的透明前景来自同一幅原画裁切，底色取玉绿。原画的[提示词和实际参考图记录](../../app-icon.generation.json)随原图保留，本批次没有调用生图服务。

在资源库根目录运行 `python tools/export_platform_icons.py --verify-only` 可比对保留文件与导出结果。系统遮罩为离线示意，真人视觉审核保留待审状态。

平台规格见 [Microsoft 图标指南](https://learn.microsoft.com/en-us/windows/apps/design/iconography/app-icon-construction)、[Apple Xcode 应用图标](https://developer.apple.com/documentation/xcode/configuring-your-app-icon)、[Apple 应用包图标](https://developer.apple.com/library/archive/documentation/CoreFoundation/Conceptual/CFBundles/BundleTypes/BundleTypes.html)、[Android 自适应图标](https://developer.android.com/develop/ui/compose/system/icon_design_adaptive)、[华为分层应用图标](https://developer.huawei.com/consumer/cn/doc/harmonyOS-guides/layered-image/)、[华为启动窗配置](https://developer.huawei.com/consumer/en/doc/HarmonyOS-Guides/launch-page-config/)和 [MDN 网页图标](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/rel#icon)。
