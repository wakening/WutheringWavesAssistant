## 🔧 从源码安装（Conda）

### 1️⃣ 安装 Conda

群文件里有，或点击 [Miniconda官方链接](https://repo.anaconda.com/miniconda/Miniconda3-py312_24.11.1-0-Windows-x86_64.exe) 下载
Miniconda  
安装时点击选项：  
Next -> I agree ->  Just Me (recommended) -> Next -> Next ->  
Add miniconda3 to my PATH environment variable -> Install  
安装完成后，任意打开一个**新的 powershell 窗口**，准备初始化conda
```powershell
conda -V
conda init powershell
```
执行后没有红色异常文字，这步就完成了，**关闭 powershell 窗口**

### 2️⃣ 安装 Git

前往 [Git 官网（右下角有个显示器，点击 Download for Windows）](https://git-scm.com/) 下载并安装 Git，全程保持默认设置。

### 3️⃣ 准备环境

- 选择一个**路径中不包含中文**的文件夹来存放本项目。
- **以管理员身份**打开一个**新的 PowerShell 窗口**。

### 4️⃣ 下载项目

```powershell
git clone https://github.com/wakening/WutheringWavesAssistant.git

或者使用免费的国内加速代理，任选其一：
git clone https://ghproxy.net/https://github.com/wakening/WutheringWavesAssistant.git
git clone https://ghfast.top/https://github.com/wakening/WutheringWavesAssistant.git
git clone https://gitclone.com/github.com/wakening/WutheringWavesAssistant.git
```

### 5️⃣ 安装依赖

管理员身份打开powershell，设置允许执行脚本，执行过一次即可
```powershell
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
```
开始安装依赖
```powershell
cd WutheringWavesAssistant
./scripts/rebuild_conda_env.ps1
```

按照提示选择GPU或CPU环境安装，新N卡输入1，新老N卡都可以输入4，A卡输入3， 回车，等待脚本执行完成，若失败可以重跑，有红色文字即为失败，黄色等为正常  

### 6️⃣ 配置文件

- **老用户**（使用过 `mc_auto_boss` 的用户）：请复制 `config.yaml` 到本目录并覆盖  
- **新用户**：直接运行，并在页面上⭐️页面上修改参数，仅连招需修改config.yaml，其他参数修改config.yaml无效  

### 7️⃣ 启动脚本

**务必以管理员身份运行**，否则无法正常工作。

激活英伟达GPU环境wwa-cuda，cpu则是wwa-cpu
```powershell
conda activate wwa-cuda
```
激活后运行程序
```powershell
python main.py
```

若能正常运行，后续可双击启动器 WWA.exe 运行，AMD GPU用户到群里下载CPU版启动器  

### 8️⃣ 更新脚本

```powershell
git pull
```

若正常不报错，后续可双击更新器 WWA_updater.exe 更新并运行  
更新后若无法运行或窗口出现闪烁，可看下方常见问题  

### 9️⃣ 管理环境

查看conda里所有的环境:
```powershell
conda env list
```
卸载环境
```powershell
conda remove --name wwa-cuda --all -y
```

---

## ❓ 常见问题

### ⚠️ 脚本无法运行？

确保 **PowerShell 以管理员身份运行**，并且 Conda 和 Git 均已正确安装。

### ⚠️ 依赖安装失败？

重新运行 `./scripts/rebuild_conda_env.ps1` 以重建环境。
