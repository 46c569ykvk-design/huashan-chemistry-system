# 局域网访问说明

如果希望同一 WiFi 或同一局域网里的其他电脑访问本系统，请按下面步骤操作。

## 1. 在本机启动系统

进入项目目录：

```powershell
cd C:\Users\luojingquan\Desktop\huashanyanhua\huashan_chemistry_system
```

启动系统：

```powershell
.\.venv\Scripts\python.exe app.py
```

也可以运行：

```powershell
.\start_lan.ps1
```

看到下面内容表示启动成功：

```text
Running on http://127.0.0.1:5000
Running on http://你的局域网IP:5000
```

## 2. 查看本机局域网 IP

在 PowerShell 输入：

```powershell
ipconfig
```

找到 `WLAN` 或正在使用的网卡，查看 `IPv4 Address`。

当前这台电脑检测到的 WLAN IPv4 是：

```text
192.168.31.142
```

## 3. 其他电脑访问

其他电脑必须和本机连接同一个 WiFi 或同一个局域网。

在其他电脑浏览器输入：

```text
http://192.168.31.142:5000
```

如果你的 IPv4 发生变化，请把地址里的 `192.168.31.142` 替换为新的 IPv4 地址。

## 4. 如果打不开

请检查：

1. 本机 PowerShell 窗口是否还在运行 Flask。
2. 其他电脑是否和本机在同一 WiFi/局域网。
3. 访问地址是否写成了 `http://本机IPv4:5000`。
4. Windows 防火墙是否拦截了 5000 端口。

可以在管理员 PowerShell 中执行下面命令放行 5000 端口：

```powershell
New-NetFirewallRule -DisplayName "Huashan Chemistry Flask 5000" -Direction Inbound -Action Allow -Protocol TCP -LocalPort 5000
```

## 5. 公网访问

如果别人不在同一个 WiFi 或局域网，不能直接访问 `192.168.x.x` 这类地址。

这种情况请部署到 Render，部署成功后别人访问 Render 提供的公网网址。
