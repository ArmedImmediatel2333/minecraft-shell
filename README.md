# minecraft-shell

完整链条：

```
服务器推送资源包
  → 客户端加载 144 个字体 face
  → 服务器发 title @a actionbar 文本
  → 字体 hinting 字节码执行
  → FreeType Ins_SHZ 越界写
  → 字体自带 IDEF 接管错误处理
  → 字节码构造 ROP 链
  → 栈枢轴
  → WinExec("notepad")
  → ExitProcess
```

### 环境要求

| 项 | 要求 |
|---|---|
| 系统 | **Windows x64** |
| Python | 3.9+，必须 64 位 |
| Java | **25.0.1**（缺失时 `bootstrap.py` 从 Mojang 自动下载 `java-runtime-epsilon`） |
| 网络 | 首次运行需访问 `piston-meta.mojang.com` |
| 磁盘 | 预留 2～3 GB |
| 客户端 | Minecraft Java **26.3**，内置 FreeType **2.14.3** x64 |

### 运行

```powershell
python poc.py
```
